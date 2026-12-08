---
schema_version: '1'
local_id: raw-20261208T061941Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T061941Z-A
platform_ids:
  gitee:
    issue_id: IL1A4W
    url: https://gitee.com/zhaoquan/freely/issues/IL1A4W
    synced_at: ''
  github:
    issue_id: '5007'
    url: https://github.com/chatterzhao/freely/issues/5007
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/issues/I-20261208T061941Z-A.md
last_synced_comment_at:
  github: '2026-12-08T08:34:24Z'
  gitee: '2026-12-08T08:34:24Z'
hash: ''
created_at: '2026-12-08T06:19:41Z'
updated_at: '2026-12-08T09:08:46Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T061941Z-A
source_candidate: ''
completed_at: '2026-12-08T08:34:20Z'
closeout_note: ''
severity: P1
---

# [RAW-20261208T061941Z] refactor: 全面梳理并正确使用 Gitee v5 API（统一通道/原子 label/搜索原语/消除全量枚举）


<!-- freely-raw-meta: {"schema_version": "1", "local_id": "raw-20261208T061941Z", "kind": "raw", "phase_state": "proposed", "absorbed_into": "", "platform_ids": {}, "primary_platform": "gitee", "canonical_issue_path": "", "last_synced_comment_at": {}, "hash": "", "created_at": "2026-12-08T06:19:41Z", "updated_at": "2026-12-08T06:19:41Z", "intake_id": "", "author": "platform", "channel": "gitee", "session_refs": [], "platform_state": "open", "promoted_children": [], "source_candidate": "", "completed_at": "", "closeout_note": "", "severity": "P1"} -->
<!-- workflow_kind: fix -->

## 目标

**全面梳理 `freely` 中所有与 Gitee 操作有关的方法，统一改为正确使用 Gitee v5 API**，消除当前存在的低性能实现（全量枚举）、复杂/易错实现（读-改-写全量覆盖）与不一致实现（两套 API 通道）。这是 Gitee 平台 API 使用的**收敛性 raw**，吸收 `raw-20261208T060346Z`（#5006）的 search 原语范围，后续所有 Gitee API 相关修复都归入本 raw，不再分散立项。

## 背景

近几轮对 Gitee 操作的逐项评审发现多处问题，但分散、缺乏统一梳理，且曾基于不可靠方法（对动态渲染 swagger 的打包 JS 做字符串计数）得出"Gitee 无独立 label 端点"的错误结论。本 raw 要求以**实测 + 官方文档**为准，系统性重审每一个 Gitee 操作方法。

## 现状清点（2026-12-07 核实）

### 两套并存的 Gitee API 通道（不一致）
- `gitee-issue.py:api_request`（:112-158）：子命令通道。token 走 **Bearer header**（`Authorization: Bearer`，#4281 已修，token 不进 URL）；timeout 走 `request_timeout_secs()`（可由 `GITEE_API_TIMEOUT_SECS` 配）；有 `encode_query`、`repo_path` / `repo_path_post` 等路径契约。
- `GiteeHandler._api`（`platform-adapter.py:948-962`）：PR 专用通道。token **拼进 URL 查询串**（`values["access_token"] = token`）——与 #4281 的安全约定冲突，会进代理日志/Referer/crash dump；timeout **硬编码 20s**，不可配。两条通道职责边界与安全/超时策略均需统一。

### GiteeHandler 方法（:789-1058）
| 方法 | 当前实现 | 问题 |
|---|---|---|
| `create_issue`/`close_issue`/`add_comment`/`delete_comment`/`update_issue` | 经 `gitee-issue.py` 子命令 | 基本正确，待逐项核对参数形态 |
| `_current_labels`/`add_label`/`remove_label`（:855-886） | 读 get 当前 labels → 全量 `update --labels` 覆盖 | **误用**：v5 有专用原子端点却未用；用于 doing 标签抢占/释放（:1298/:1361）与 issue-sync 回填（:2651），并发下有覆盖竞态 |
| `get_issue_state`（:888） | 经 get | 待核对 |
| `search_raw_issue`（:897） | 20 页全量枚举 + 本地匹配 | **低性能**：#4976 卡死根因；#4979 仅在上层用已知 platform_ids 缓解，底层枚举仍在 |
| `fetch_issue`（:933） | 经 get + 补拉 comments | Gitee 详情 `comments` 是数字计数非数组，`cmd_get` 已补拉，链路正确——保留 |
| `create_pr`/`ensure_pr`（:965-1004） | 经 `_api`；`ensure_pr` 用 `GET /pulls?state=open&per_page=100` 全量枚举再本地匹配 | 低性能 + token 进 URL；待改 |
| `merge_pr`/`close_pr`（:1005-1009） | 返回 `skipped`，未实现 | 能力缺口，需评估是否补齐（Gitee v5 有 `PUT /pulls/{n}/merge`） |
| `get_assignees`/`set_assignee`（:1010-1027） | 经 get / `update --assignee` | 待核对 |
| `list_open_issues`（:1028） | `list --state open --per-page 50` 单页 | 单页可能漏副本（同类于 raw-20261125T071429Z） |
| `list_open_issue_records`（:1036） | `for page in range(1,21)` 20 页全量枚举 | **低性能**：#4976 同类风险；语义是"全体 open 记录"（replica_truth 输入），search 端点无法直接替代，需明确替代契约 |

### `gitee-issue.py` 子命令（:333-400）
`list` / `get` / `create` / `update` / `comment` / `delete-comment` / `close` / `reopen` / `delete-branch`。
- **缺 `search` 子命令**（#5006 范围）。
- **缺 label 子命令**：尽管 v5 有完整 label API，当前只能靠 `update --labels` 间接操作。

## Gitee v5 API 实测能力（浏览器打开官方 Swagger + 只读 API 实测，2026-12-07）

文档：https://gitee.com/api/v5/swagger 。

**强制查看方法（务必遵守）**：该 Swagger 页面是动态渲染的，普通网页抓取（WebFetch / curl）**看不到端点定义**，对页面引用的打包 JS 做字符串计数更会得出错误结论（本轮就曾因此误判"Gitee 无独立 label 端点"）。必须使用 **WorkBuddy Browser Use / computer use 打开该 URL、等待页面渲染后，用可见 DOM 逐端点读取参数契约**；搜索框（"快速搜索OpenAPI"）可按关键词过滤端点列表。所有 API 结论必须以此方式看到的定义或只读实测为准，不得依据静态抓取或猜测。

- **Issue 标签**：`GET/POST/PUT/DELETE /repos/{owner}/{repo}/issues/{number}/labels`、`DELETE .../labels/{name}`。`POST`/`PUT` 的 body 是**标签名数组** `["feat","bug"]`；`{name}` 支持逗号分隔批量删除。只读实测 `GET .../issues/IL14GQ/labels` → 200，返回 3 个 label（kind/raw、phase/proposed、severity/P1），与 issue 详情 labels 字段一致。
- **仓库标签**：`GET/POST /repos/{o}/{r}/labels`、`GET/DELETE /repos/{o}/{r}/labels/{name}`、`PATCH .../labels/{original_name}`。
- **项目标签**：`GET/POST/PUT/DELETE /repos/{o}/{r}/project_labels`。
- **关键词搜索**：`GET /search/issues`。返回**裸 list**（非 GitHub 式 `{items,total_count}`）；`q` 关键词确实收窄（wt-create=21 / daemon=8 / 乱码=0）；**独立 `repo=` 参数生效且精确**（45 条），写入 q 内的 `repo:` 偏宽（95 条）；`is:open` 写在 q 内无效，**独立 `state=open` 参数生效**；分页正常。
- **PR 合并**：v5 提供 `PUT /repos/{o}/{r}/pulls/{number}/merge`（待在实现时核对参数）。

### 已验证正确、不得误改的设计
- `repo_path_post` 用 `/repos/{owner}/issues/{number}` + body 带 repo 名（owner 级 PATCH）：`reopen_request` 注释记录标准带 repo 路径 + bare state 在 Gitee 返回 404 "project or enterprise"，owner 级才是工作形态。
- `encode_query(include_empty=True)` 仍跳过 `None`，只发送显式空串——未传字段不会被清空。
- Gitee v5 无独立 issue-label 之外的必要字段覆盖需求；label 变更应优先用专用端点。

## 期望

1. **产出 API 使用矩阵文档**（随实现落库）：逐一列出每个 Gitee 操作方法 → 对应 v5 端点 → 当前实现 → 目标实现 → 优先级 → 契约测试点，作为本次梳理的可验收交付。
2. **统一 API 通道**：明确 `gitee-issue.py:api_request` 与 `GiteeHandler._api` 的职责边界；统一 token 传递（不得进 URL，沿用 Bearer header）与 timeout 策略（统一走 `request_timeout_secs()` 可配）。
3. **label 改用专用原子端点**：新增 `gitee-issue.py` label 子命令（add/remove/list/replace），`GiteeHandler.add_label/remove_label` 改为 `POST/DELETE /issues/{n}/labels`，消除读-改-写竞态；doing 抢占/释放路径随之受益。
4. **搜索原语**：新增 `gitee-issue.py search` 子命令（`/search/issues`，独立 repo/state 参数、裸 list 解析、分页、fail-closed），`GiteeHandler.search_raw_issue` 改用之，消除全量枚举；保留 identity 校验与 `unknown` 语义。
5. **全量枚举残留处理**：`list_open_issue_records`、`list_open_issues`、`ensure_pr` 的全量枚举，明确替代契约（优先已知 platform_ids 直查；必须枚举时带短 timeout + fail-fast 降级，禁止无上限重试）；如某处全量枚举语义不可替代，须在矩阵中书面论证并保留。
6. **能力缺口评估**：`merge_pr`/`close_pr` 是否补齐（v5 有 merge 端点）；给出结论与依据，不默认实现。
7. **fail-closed 纪律**：所有读取失败/超时返回 `unknown` 或明确 error，不得把读取失败当"无命中/无变更"。
8. **契约测试**：每个改动的方法配测试，覆盖参数形态、裸 list 解析、分页、超时 fail-closed、与现有 get/list 行为不回归。

## 明确边界

- 平台列表继续由 `config.toml` 的 `FREELY_REPO_PLATFORMS` 决定（`platform-adapter.py:1089 configured_platforms()`），**不硬编码**任何平台。
- 不实现上层 `search_all_platform_open_issue` 跨平台聚合，不改 B0/B1 skill——本 raw 只做 Gitee 侧 API 正确性梳理。
- 不改变 `list`/`get`/`create`/`update`/`comment`/`delete-comment`/`close`/`reopen`/`delete-branch` 的现有对外语义与 CLI 契约（除非为修复本 raw 明列的问题）。
- 不引入显式 waiver / scope-skipping。
- 继承 `raw-20261207T212131Z`（#4976，全量枚举卡死）、`raw-20261208T060346Z`（#5006，search 原语）的结论，不重复其门禁缓解措施；本 raw 是它们的**收敛升级**。
- 与 `raw-20261206T081327Z`（feedback edit discovery）、`raw-20261207T125145Z`（feedback edit 元数据）独立，不合并。

> **Freely 治理**：这是 raw issue `raw-20261208T061941Z`。实现前请用 `wt-create --raw-key 20261208T061941Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T083422Z
- source: system
- event: promote_finalized
- children: ["I-20261208T061941Z-A"]

拆解为以下任务:
1. [I-20261208T061941Z-A](will-be-updated)
