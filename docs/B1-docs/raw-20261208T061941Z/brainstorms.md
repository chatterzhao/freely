---
b1_id: B1-20261208T061941Z
phase_state: completed
source_raw: raw-20261208T061941Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1A4W
produced_candidate: C-20261208T061941Z-A
created_at: 2026-12-08
---

# B1_IBM: 全面梳理并正确使用 Gitee v5 API（收敛 raw）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）：
  - 通道名 `api_request` / `GiteeHandler._api` / `access_token` / `request_timeout_secs` →
    命中 `scripts/runtime/gitee-issue.py:112-158`（Bearer + 可配 timeout）、
    `scripts/sync/platform-adapter.py:973-988`（token 进 URL + 硬编码 20s）。
  - label 机制 `_current_labels` / `add_label` / `remove_label` / `update --labels` →
    命中 `platform-adapter.py:855-886`（读-改-写全量覆盖）、`:1323/:1386/:2678`（doing 抢占/释放、issue-sync 回填）。
  - 全量枚举 `search_raw_issue` / `list_open_issue_records` / `list_open_issues` / `ensure_pr` →
    命中 `platform-adapter.py:934-956`（已由 raw-20261208T060346Z 改为搜索）、`:1005-1028`、`:1053-1092`。
- 怀疑多份文档：是——「raw issue 现状清点」「两套通道实现」「历史 label 误判（曾据打包 JS 字符串计数断言 Gitee 无独立 label 端点）」「#4976/#4979 门禁缓解」需交叉核对。
- 三类分层表：
  - 当前生效实现：`gitee-issue.py` 子命令 + `platform-adapter.py:GiteeHandler`——现状。
  - 历史局部文档：raw-20261207T212131Z（#4976 全量枚举卡死）、raw-20261208T060346Z（#5006 search 原语，已落地）——背景/已吸收。
  - 当前权威恢复点：raw issue「Gitee v5 API 实测能力」节（浏览器可见 Swagger DOM + 只读实测）——当前真相。
- 矛盾清单：① 两通道 token/timeout 策略分叉（URL token vs Bearer；20s 不可配 vs 可配）；
  ② v5 有原子 label 端点却用读-改-写；③ 搜索原语已落地但仍残留三处全量枚举；④ merge/close PR 能力缺口未评估。
- 二元决策：**继续**。方向：以矩阵交付为验收物，逐项统一通道、原子化 label、约束枚举、书面评估缺口。

### 外部锚点（引用原文，至少两类）

- raw issue 现状清点：「`GiteeHandler._api`（`platform-adapter.py:948-962`）：token 拼进 URL 查询串…timeout 硬编码 20s，不可配」。
- raw issue 实测能力：「`GET/POST/PUT/DELETE /repos/{owner}/{repo}/issues/{number}/labels`…POST/PUT 的 body 是标签名数组…`{name}` 支持逗号分隔批量删除」。
- raw issue 实测能力：「PR 合并：v5 提供 `PUT /repos/{o}/{r}/pulls/{number}/merge`（待核对参数）」。
- 已验证正确设计：「`repo_path_post` 用 owner 级 PATCH + body 带 repo 名；标准 repo 路径 state=open 在 Gitee 返回 404」。
- 强制查看方法：「Swagger 动态渲染，普通抓取看不到端点；必须浏览器 DOM 逐端点读取，不得静态抓取或猜测」。

- 判定（五选一，必须给证据）：**refactor/收敛修复**——多处低性能/易错/不一致实现并存，已有原子端点与实测证据支撑统一。
- 与既有断言的冲突：无——改动收敛到既有契约（Bearer/可配 timeout 已在子命令通道生效）；不改 get/list/create/update/comment/close/reopen/delete-branch 语义。
- 影响面：`platform-adapter.py` 的 `_api`/`_run`/label/枚举方法；`gitee-issue.py` 新增 `label` 子命令与 `json_body`；新测试与 `bin/test-all`。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（workflow capability）——Gitee 平台 API 使用的统一治理。
- Q2 职责边界：唯一低层真源 `gitee-issue.py:api_request`；`_api` 只作薄 PR 包装、复用同一策略。
- Q3 结构性冲突：无——不新增工位/流程；仅收敛已有实现。
- Q4 门禁失配：无——不改门禁判据，只修实现与补契约测试。

## Input

- raw-20261208T061941Z（Gitee IL1A4W / GitHub #5007），P1，kind=fix；吸收 raw-20261208T060346Z 的 search 原语范围。

## Brainstorm

### Option A（采纳）：矩阵交付 + 逐项收敛
- 先产出 API 使用矩阵作为可验收交付物；再统一通道策略、原子化 label、约束枚举、书面评估缺口。
- 好处：每项改动有测试钉住，边界清晰；不推翻既有 PR 门禁语义。
- 代价：需要 RED→GREEN 全流程与较多治理文档。

### Option B（否决）：`_api` 直接改为调用 `api_request`
- 好处：物理上只有一条通道。
- 代价：`api_request` 在 HTTP 错误时抛 `SystemExit`（继承 `BaseException`），`create_pr`/`ensure_pr` 的
  `except Exception` 捕获不到，会击穿 PR 流程；返回结构也从 `(status, json)` 变成裸 json。回归面大——否决。

### Option C（否决）：保留读-改-写 label，仅加读超时
- 好处：不引入新子命令。
- 代价：lost-update 竞态仍在，doing 抢占与 issue-sync 回填并发下仍会互相覆盖——与 raw 目标冲突——否决。

## Decision: Option A

- 理由：以实测/官方文档为准，最小且可测地收敛；薄包装复用策略避免 PR 流程回归。
- 保底：不改 get/list/create/update/comment/delete-comment/close/reopen/delete-branch；不加 waiver；
  `merge_pr`/`close_pr` 仅书面结论不实现；全量枚举不可替代处书面论证。

## Candidate

- candidate_id: C-20261208T061941Z-A
- status: promoted
- milestone: M-20261208T061941Z-A
- promoted_issue_id: I-20261208T061941Z-A
