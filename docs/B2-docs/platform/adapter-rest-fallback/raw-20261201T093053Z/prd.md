# PRD — adapter 写路径统一候选链与自动回退（GraphQL → REST）

- issue_id: I-20261201T093053Z-A
- raw: raw-20261201T093053Z（GitHub #4801 / Gitee IKZFDW）
- story: docs/B2-docs/platform/adapter-rest-fallback/

## 问题

`platform-adapter.py` 的 GitHub 写动作（create/update/comment/close/delete/label-bootstrap）全部走 `gh issue …`（GraphQL）。GitHub 的 GraphQL 不接受细粒度 PAT（`github_pat_…`），于是：

- `freely feedback` 每条 raw 都 PARTIAL：gitee 建成、github 报 `Resource not accessible by personal access token (createIssue)`；
- 同一 token 走 REST `POST /repos/{owner}/{repo}/issues` 返回 201（2026-12-01 实测建成 #4800、#4801）；
- 适配层的 list 读取早已有 REST 回退先例（`_open_issue_records_via_rest`），写路径从未覆盖。

## 目标

1. GitHub 写动作按有序候选执行：**GraphQL → REST**，首个成功即返回，`used-strategy` 可观测。
2. 权限类失败继续下一候选；网络/5xx/超时属“不确定”，先查重再创建，避免重复。
3. 全部候选失败时，错误聚合每条候选原因；PARTIAL（rc=3）语义不变。
4. REST 建单路径保证标签落地（bootstrap + 回读），不静默丢标签。
5. delete 保持 GraphQL-only 并显式说明（REST 无端点），可审计。

## 非目标

- Gitee handler（纯 REST）。
- 第三层“直接 HTTP”候选（结构留位，见 revisit_trigger）。
- GitHub 既有 `add_label`（标签更新）缺口。

## 验收（详见 verification/pre-tests.md）

- AT-001 候选顺序与 used-strategy（create/comment/close/update；GraphQL 成功时 REST 零调用）。
- AT-002 全失败聚合 `graphql:` + `rest:`。
- AT-003 幂等（不确定→查重；权限→不查重）与 delete 可审计。
- AT-004 REST 标签 bootstrap + 回读一致性。
- AT-005 CLI 级端到端（bash + PATH gh stub）：rc=0/used-strategy；双平台均 created；双失败 rc=3。
- AT-006 station `bin/test-all --ci` rc=0 + 真实细粒度 PAT 探针（create 探针 issue 以 `[PROBE-…]` 标注，close+注释清理）。

## 风险

- 误判可回退掩盖真错误 → 错误保留双原因；PARTIAL 不变。
- 重复建单 → 不确定类失败先查重（identity 正则与 `search_raw_issue` 同源）。
