---
schema_version: '1'
local_id: raw-20261208T063451Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T063451Z-A
platform_ids:
  gitee:
    issue_id: IL1AFO
    url: https://gitee.com/zhaoquan/freely/issues/IL1AFO
    synced_at: ''
  github:
    issue_id: '5010'
    url: https://github.com/chatterzhao/freely/issues/5010
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/issues/I-20261208T063451Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T06:34:52Z'
updated_at: '2026-12-08T20:27:13+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261208T063451Z-A
source_candidate: ''
completed_at: '2026-12-08T12:35:00Z'
closeout_note: ''
severity: P1
---

# feat: B0 增加仓库级平台 open issue 关键词广搜与多 issue 治理编排（依赖 Gitee v5 搜索原语）

## 背景 / 问题

`freely-doc-B1_IBM-execution` §B0 前置「关键词广搜 + 多文档交叉」当前只搜 `docs/ bin/ .freely/`（SKILL.md:71），平台 issue 只作为人工临时 `gh issue list` 的补充。由此产生三个具体缺口：

1. **不搜平台 open issue**：B0 不主动在「当前仓库」范围内按 `q` 关键词检索 GitHub/Gitee 的开放 issue；只靠本地文档和手工罗列，容易漏掉已有 claim、重复立项。
2. **不把 issue 当 claim 证伪**：SKILL.md 全文无 `claim / 证伪 / 不可信` 纪律；现有 issue 的描述被当作事实，而不是待验证断言。
3. **无多 issue 治理编排**：即使检索到多个相关 issue，也没有「完全合并 / 部分覆盖 / 依赖排序」的判定结构与后续治理动作。`absorbed_into` 只能表达单点吸收；`depends_on` 目前只是分支依赖补充，不是 issue 间依赖字段。

结果：同一主题会出现多张平台 issue（本次会话中 feedback edit 相关 issue，以及 #5006 被 #5007 吸收前的重叠，都是实例），B0 结论无法收敛到可执行的治理动作。

## 依赖（前置，不在本 raw 内实现）

本 raw 的实施依赖 `raw-20261208T061941Z`（GH #5007 / Gitee IL1A4W）先完成 Gitee v5 API 收敛，尤其是 `gitee-issue.py search` → `GET /v5/search/issues` 原语（独立 `repo` / `state` 参数、`q` 关键词、分页、fail-closed）。在该 raw 落地前，本 raw 只做设计与提示词研究，不改代码。

## 已实测的搜索契约（2026-12-07 只读验证）

| 项目 | GitHub | Gitee |
|------|--------|-------|
| 端点 | `GET /search/issues` | `GET /api/v5/search/issues` |
| 仓库范围 | `q` 内 `repo:owner/name` 限定符 | **独立 `repo=owner/name` 参数**（写在 `q` 里偏宽） |
| 状态过滤 | `q` 内 `is:issue is:open` | **独立 `state=open` 参数**（`is:open` 写在 `q` 里不生效） |
| 多个关键词 | 空格分隔 = **AND 交集**；显式大写 `OR` = 并集；引号 = 短语 | 空格 / 逗号分隔 = **OR 并集**；重复 `q` 参数 = **最后一个生效**；引号 = 短语 |
| `+` 连接 | urlencode 后为 `%2B`，按字面量处理，不等价于空格 | 实测 `q=feedback+daemon` → 0 命中；必须传真正的空格字符 |
| 响应 | `{items, total_count}` | **裸 list**，无 `total_count` |

实测样例（均为当前仓库、open）：
- GitHub：`feedback daemon` → 2（AND）；`feedback OR daemon` → 10（并集）；`"feedback edit"` → 2（短语）。
- Gitee：`q=feedback daemon`（实际 URL 中为 `%20`）→ 16（9 + 9 去重后的并集）；`q=feedback,daemon` → 16；`q=feedback+daemon` → 0；`q=feedback&q=daemon` → 9（仅最后一个生效）；`q="feedback edit"` → 1。

结论：跨平台统一检索**不能**把同一组关键词原样拼成 `q`。必须先定义与平台无关的检索意图（关键词组、AND/OR、短语），再按平台编译成各自的 `q` 与独立参数。

## 期望（实现）

1. 新增 `search_all_platform_open_issue(keywords, state="open", repo=None)`（或同等方法）于 `platform-adapter.py`：
   - 在**当前仓库**范围内按关键词搜索，不按 issue id / raw key（身份检索保留既有 `search_raw_issue`）；
   - 平台清单来自 `config.toml` 的 `FREELY_REPO_PLATFORMS`，不硬编码；
   - 每个平台独立返回 `ok / unknown`，`unknown` 不得被当作「无命中」，失败需 fail-closed；
   - 返回统一记录：platform、issue_id、title、url、state、labels、匹配到的关键词；按 raw-key / I-id / platform id 去重。
2. 定义检索意图编译层：GitHub 把关键词数组编译为 `q=<术语 AND 拼接>`、`OR` 显式并集、`repo:`/`is:issue is:open` 限定符；Gitee 把多个术语用**空格**拼进单个 `q`，并用独立 `repo` / `state` 参数；不得传重复 `q`，不得用字面 `+`。
3. 扩展 `freely-doc-B1_IBM-execution` §0：在本地 `docs/ bin/ .freely/` 广搜之外，增加「平台 open issue 广搜」表；把每条命中 issue 当作 **claim**，列出可证伪断言与验证结果；要求把命中 issue 与当前 raw 的关系写入 brainstorms.md。
4. 在 §0 增加「多 issue 治理表」，至少三态并给出治理动作：
   - **完全合并 / 重复**：判定为同一 claim → 收敛到唯一 owner（做 → `absorbed_into=I-*`；不做 → `dropped` + 举证），其余 issue 用 `freely comment` 留指向后关闭；
   - **部分覆盖**：保留各自 issue，用 `feedback edit` 在每条 issue 上写明负责范围与交叉引用，禁止静默重叠；
   - **依赖排序**：把 `depends_on` / `blocked_by` 升为候选文档正式字段（本地权威 + 平台 comment 镜像），据此排 milestone / candidate 顺序。
5. 提示词在 §0 结尾显式追问「治理动作是什么」，要求给出：继续 / absorbed / dropped / edit 范围 / 依赖排序，并附 issue URL + 原文证据；沿用既有 B0「不做硬门禁、以结构化表格 + 自检钉住」的哲学，不新增可被空文本绕过的强制字段门禁。

## 边界 / 不做

- 不实现 `raw-20261208T061941Z` 的 Gitee v5 通道统一（token 进 URL、硬编码 timeout、label 读-改-写、全量枚举等），本 raw 只消费其搜索原语。
- 不改现有按 raw-key / issue id 的身份检索、`wt-create --source platform` 物化流程。
- 不替代 `raw-20261205T063823Z`（外部无 raw-key issue 收养）：本 raw 对**所有** open issue 按关键词检索并治理，不限无 raw-key 的 issue。
- 不替代 `raw-20261114T095625Z`（已落地的本地广搜）：本 raw 是扩展到平台维度与多 issue 治理，不重做本地广搜。
- 不在研究阶段直接做平台写操作；治理动作在 B0 结论确定后走既有 `freely comment` / `issue-sync` 命令。

## 验收

- 在两个配置平台上用同一组关键词检索，返回各自 open issue 且语义符合上表；Gitee 返回并集、GitHub 默认交集且显式 `OR` 可并集；任一平台不可用时显式 `unknown`，不被当作空结果。
- `freely-doc-B1_IBM-execution` §0 模板与说明包含：平台 open issue 检索表、issue 即 claim 的证伪项、多 issue 三态治理表、治理动作追问。
- 用本 raw 自身做一次 dry-run：除本地命中外，至少列出一条平台 open issue 命中，并产出一行治理决策（含 URL 与原文证据）。
- 现有 raw-key 身份检索与标题规范化行为不回退。

## 关联

- 前置依赖：`raw-20261208T061941Z`（GH #5007 / Gitee IL1A4W）。
- 相邻能力：`raw-20261205T063823Z`（外部 issue 收养）、`raw-20261205T062047Z`（B1 §0 dropped 引导）、`raw-20261114T095625Z`（本地广搜，已落地）。

> **Freely 治理**：这是 raw issue `raw-20261208T063451Z`。实现前请用 `wt-create --raw-key 20261208T063451Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
