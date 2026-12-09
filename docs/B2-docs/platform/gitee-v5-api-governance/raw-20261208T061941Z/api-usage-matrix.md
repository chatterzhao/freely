# Gitee v5 API 使用矩阵 — raw-20261208T061941Z

- issue_id: I-20261208T061941Z-A
- raw: raw-20261208T061941Z (GitHub #5007 / Gitee IL1A4W, P1)
- 核实基线: 2026-12-07 官方 Swagger（浏览器 DOM 可见定义）+ 只读 API 实测；2026-12-08 实现后复核代码
- 范围: 仅 Gitee 侧 API 正确性收敛；不含跨平台聚合、不改 B0/B1 skill

> 本文件是 raw issue「期望 1」的可验收交付物。每一行列出一个 Gitee 操作方法 → v5 端点 →
> 当前实现 → 目标实现 → 优先级 → 契约测试点。「当前实现」栏以本次改动前的代码为准；
> 本次改动已落地的写「已落地」，评估后不改的写「保留（附论证）」。

## 1. 通道边界（期望 2）

Gitee 侧只允许一条**低层 HTTP 原语**和一条**薄 PR 包装**：

| 通道 | 定位 | token | timeout | 路径/参数契约 |
|---|---|---|---|---|
| `gitee-issue.py:api_request` | 唯一低层原语；所有子命令共用 | Bearer header（#4281，token 不进 URL） | `request_timeout_secs()`，读 `GITEE_API_TIMEOUT_SECS`，默认 15s | `repo_path` / `repo_path_post` / `repo_path_branch` / `repo_path_labels`；`encode_query(include_empty=True)` 跳过 `None`、只发显式空串 |
| `GiteeHandler._api` | PR 专用薄包装（`create_pr`/`ensure_pr`），**不复制传输策略** | Bearer header（本次由 URL 查询串改来） | 默认复用 `request_timeout_secs()`；枚举调用可传短 timeout | 仅 `/repos/{owner}/{repo}/pulls` 系列；返回 `(status, json)` 以维持既有调用方异常契约 |

边界理由：`_api` 若直接调用 `api_request`，后者在 HTTP 错误时抛 `SystemExit`（继承 `BaseException`，不被
`create_pr`/`ensure_pr` 的 `except Exception` 捕获），会击穿 PR 门禁流程；因此保留 `_api` 作为薄包装，
但**强制复用同一 token/timeout 策略**，杜绝策略分叉。

| 操作 | v5 端点 | 当前实现 | 目标实现 | 优先级 | 契约测试点 |
|---|---|---|---|---|---|
| `api_request` 通用传输 | 任意 | Bearer + `request_timeout_secs()`；仅支持 form body | Bearer + `request_timeout_secs()`；**新增 `json_body`**（JSON 数组）供 label 端点使用 | P1 | `test-gitee-issue-label.py::GiteeApiRequestJsonBodyTests`：Bearer header、URL 无 `access_token`、`application/json`、`json.loads(data)==[...]`、可配 timeout、form body 调用不回归 |
| `GiteeHandler._api` | `/repos/{o}/{r}/pulls*` | token 拼进 URL `values["access_token"]`；硬编码 `timeout=20` | token 仅进 Bearer header；默认 `request_timeout_secs()`；枚举调用传 `gitee_enum_timeout_secs()` | **P1（安全）** | `test-platform-adapter-gitee-api-unified.py::GiteeApiTransportTests`：URL 无 token、body 无 token、Bearer=tok、timeout 可配（4.5）、默认 15.0（非 20） |

## 2. Issue 操作矩阵

| 方法（Handler / 子命令） | v5 端点 | 当前实现 | 目标实现 | 优先级 | 契约测试点 |
|---|---|---|---|---|---|
| `create_issue` / `create` | `POST /repos/{owner}/issues`（repo 名在 body） | 子命令，基本正确 | 保留 | P3 | `test-gitee-issue-search.py::test_list_and_get_contract_does_not_regress`；`test-gitee-issue-label.py::test_existing_subcommands_do_not_regress` |
| `close_issue` / `close` | 可选 `POST .../comments` + `PATCH /repos/{owner}/issues/{n}` body 带 repo + `state=closed` | 子命令，基本正确 | 保留 | P3 | 同上（close 子命令解析不回归） |
| `add_comment` / `comment` | `POST /repos/{o}/{r}/issues/{n}/comments` | 子命令 | 保留 | P3 | 同上（comment 子命令解析不回归） |
| `delete_comment` / `delete-comment` | `DELETE /repos/{o}/{r}/issues/comments/{id}`（repo 级，非 issue 级集合） | 子命令，#4740 已修 | 保留 | P3 | `test-comment-delete-command.py`；解析不回归 |
| `update_issue` / `update` | `PATCH /repos/{owner}/issues/{n}` body 带 repo | 子命令 | 保留；`--labels` 仍可用于整单覆盖，但 label 专用操作改走新端点 | P3 | `test-gitee-issue-label.py::test_existing_subcommands_do_not_regress` |
| `_current_labels` / `add_label` / `remove_label` | `GET/POST/PUT/DELETE /repos/{o}/{r}/issues/{n}/labels`（DELETE 支持 `{name}` 逗号批量） | 读 get → 全量 `update --labels` 覆盖；并发下有 lost-update 竞态 | **已落地**：Handler 改调 `label add/remove` 子命令，单次原子 POST/DELETE；删除 `_current_labels`（不再有读取回退） | **P1（竞态）** | `test-platform-adapter-gitee-api-unified.py::GiteeAtomicLabelTests`：仅一次 `label` 调用、无 `get`/`update`、失败不回退读改写 |
| `label` 子命令（新增） | 同上 | 不存在 | **已落地**：`add`→POST JSON 数组、`replace`→PUT JSON 数组、`remove`→DELETE 编码后的 `{name}`、`list`→GET；slash 标签百分号编码，逗号保留批量语义 | **P1** | `test-gitee-issue-label.py::GiteeIssueLabelCliTests`：四个 action 的 method/path/json_body；`--labels` 必填；全局 `--repo` 归一化；`COMMAND_NAMES` 含 label |
| `get_issue_state` / `get` | `GET /repos/{o}/{r}/issues/{n}` | 子命令 | 保留 | P3 | `test-gitee-issue-search.py::test_list_and_get_contract_does_not_regress` |
| `fetch_issue` / `get`(+comments) | `GET .../issues/{n}` + `GET .../issues/{n}/comments` | `cmd_get` 检测到 `comments` 是数字计数后补拉数组 | 保留（链路正确） | P3 | `test-platform-adapter-gitee-search.py`；解析不回归 |
| `get_assignees` | `GET .../issues/{n}` → `assignee.login` | 子命令 get | 保留 | P3 | `test-gitee-issue-search.py` 解析不回归 |
| `set_assignee` | `PATCH /repos/{owner}/issues/{n}` `--assignee` | 子命令 update | 保留 | P3 | 同上 |
| `reopen` | `PATCH /repos/{owner}/issues/{n}` + body 带 repo + `state=open` | `reopen_request` owner 级路径（标准 repo 路径 404） | 保留（已验证不可误改） | P3 | `test-gitee-issue-reopen-path.py` 8/8 |

## 3. 搜索与全量枚举矩阵

| 方法 | v5 端点 | 当前实现 | 目标实现 | 优先级 | 契约测试点 |
|---|---|---|---|---|---|
| `search` 子命令 / `search_issues` / `search_raw_issue` | `GET /search/issues` | **已落地（raw-20261208T060346Z，commit dd258e415）**：独立 `repo`/`state` 参数、裸 list 解析、单读；`state=all` 保留历史副本覆盖 + 本地 identity 校验；失败返回 `None`（unknown，非无命中） | 保留 | P0 | `test-gitee-issue-search.py` 17/17 + `test-platform-adapter-gitee-search.py` 2/2 |
| `list_open_issues` | `GET /repos/{o}/{r}/issues?state=open&per_page=50` | 单页、无 timeout、读失败静默返回 `{}` | **已落地**：追加 `timeout=gitee_enum_timeout_secs()`（默认 5s、可配）；失败仍 `{}`（无重试） | P2 | `test-platform-adapter-gitee-api-unified.py::GiteeEnumerationDegradationTests`：timeout 存在且 ≤5、env 可配 2.0、失败仅 1 次调用 |
| `list_open_issue_records` | `GET /repos/{o}/{r}/issues?state=open&per_page=100&page=1..20` | 20 页全量枚举、无 timeout；失败已 fail-fast 并置 `read_health` | **已落地**：每页带短 timeout；首失败即返回 `{}` 并置 `read_health.ok=False,partial=True`；20 页上限保持（不引入无上限重试）。**全量枚举语义不可替代**（见 §5 论证） | P2 | 同测试类：首失败仅 1 次调用 + `read_health`；短页 1 次调用且 `ok=True` |
| `ensure_pr` | `GET /repos/{o}/{r}/pulls?state=open&per_page=100` + `PATCH /pulls/{n}` / `POST /pulls` | 单次全量枚举、无 timeout；读失败已返回 error（不创建） | **已落地**：枚举 GET 带短 timeout；读失败仍返回 error（**禁止静默创建重复 PR**） | P2 | 同测试类：GET 带 timeout ≤5；读失败不调用 `create_pr`、返回 `status=error` |

## 4. 能力缺口评估（期望 6）

| 方法 | v5 端点 | 当前实现 | 目标实现 | 优先级 | 契约测试点 |
|---|---|---|---|---|---|
| `merge_pr` | `PUT /repos/{o}/{r}/pulls/{n}/merge` | 返回 `skipped` | **保留（不实现）**：v5 有端点，但合并涉及仓库分支保护、CI 门禁与 `pr-merge-guarded` 的权力边界；本 raw 仅要求书面结论（见 §6），不默认实现 | P3 | `test-platform-adapter-gitee-api-unified.py::GiteeDocumentedGapTests`：pin `skipped`，未来任何实现须为显式决策 |
| `close_pr` | Gitee v5 无与 GitHub `PATCH /pulls/{n} state=closed` 等价的已验证端点 | 返回 `skipped` | 保留（同上，且端点契约未实测确认） | P3 | 同上 |

## 5. 全量枚举不可替代的书面论证（期望 5）

- `list_open_issue_records` 的语义是「本平台**全体** open 记录」，直接作为 `replica_truth` 输入门禁。
  `/search/issues` 必须有关键词 `q`，**无法表达「全体」**；改用搜索会把关键词未覆盖的副本误判为已关闭
  （同类于 raw-20261125T071429Z 的单页漏副本）。因此保留分页枚举，但每页短 timeout + 首失败 fail-fast，
  且 20 页上限是**硬边界**（非无上限重试）。
- `ensure_pr` 的枚举用于按 `head`/`base`/`owner` 三元组判定 PR 是否已存在；Gitee v5 无按 head+base
  精确查询的已验证端点，故保留单次 `GET /pulls` 枚举，但短 timeout + 读失败不创建（宁可报错，不可重复建 PR）。
- `list_open_issues` 为上层状态快照提供轻量读取；单页语义保留（非门禁真源），仅补 timeout。

## 6. 决策与残余风险

1. **token/timeout 统一**：采用「薄包装复用策略」而非「`_api` 直接调 `api_request`」——后者抛 `SystemExit`
   会击穿 PR 流程。已用 Bearer header 替换 URL token，PR 创建/幂等路径的 form body 与返回结构不变。
2. **label body 形态**：按 Swagger 可见定义与只读实测，add/replace 发送**标签名 JSON 数组**；为此给
   `api_request` 增加 `json_body` 参数（纯增量，既有 form body 调用零影响）。remove 用逗号批量 DELETE，
   含 `/` 的标签名（如 `kind/raw`）做百分号编码以保持在单个 path 段内。
3. **label `already` 语义变化**：旧实现在标签已存在时返回 `already: True`；原子 POST 幂等化后不再做预读，
   该字段不再返回。`doing` 抢占/释放（:1323/:1386）与 issue-sync 回填（:2678）只消费 `status`，不受影响；
   并发互斥仍由上层 `doing` 状态机负责，原子写只消除 lost-update（见 IDN residual_risk）。
4. **能力缺口**：`merge_pr`/`close_pr` 不实现——合并权归 `pr-merge-guarded`，且 close 端点契约未实测确认。

## 7. 验证状态（RED → GREEN）

| 项 | RED | GREEN |
|---|---|---|
| `test-gitee-issue-label.py`（11 测试） | 9 errors（`cmd_label`/`json_body` 不存在） | 11 OK |
| `test-platform-adapter-gitee-api-unified.py`（15 测试） | 6 failures + 4 errors（token 在 URL、timeout=20、无 label 子命令、无 enum timeout） | 15 OK |
| 搜索既有测试（17 + 2） | — | 17 OK + 2 OK |
| Gitee 既有回归（delete-branch/reopen/search-known-id） | — | 8 + 2 + 3 OK |

证据日志：`verification/test-evidence/red-label.log`、`red-adapter.log`、`green-all.log`（git 跟踪）。
