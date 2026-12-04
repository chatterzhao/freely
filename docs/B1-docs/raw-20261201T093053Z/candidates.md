---
candidate_id: C-20261201T093053Z-A
status: promoted
source_raw: raw-20261201T093053Z
created_at: 2026-12-01
milestone: M-20261201T093053Z-A
---

## C-20261201T093053Z-A: adapter 写路径统一候选链与自动回退（GraphQL → REST）

- candidate_format_version: v2
- title: GitHub 写路径只走 GraphQL，细粒度 PAT 下一律被拒；改为多候选自动回退
- milestone: M-20261201T093053Z-A
- status: promoted
- promoted_issue_id: I-20261201T093053Z-A
- promoted_issue_path: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/issues/I-20261201T093053Z-A.md
- design_verdict: 设计不完整（list 已有 REST 回退先例，写路径从未覆盖）
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform-adapter.py:326 「create_issue … gh issue create」（GraphQL createIssue）
  - docs/system/workspace/scripts/sync/platform-adapter.py:344/352/357/364 「close/comment/update/delete 同样 gh issue …」
  - docs/system/workspace/scripts/sync/platform-adapter.py:310-324 「ensure_github_labels … GitHub does NOT auto-create labels」
  - docs/system/workspace/scripts/sync/platform-adapter.py:510-530 「_open_issue_records_via_rest … GraphQL 504 … REST is independent」
  - docs/system/workspace/scripts/tests/test-platform-adapter-github-rest-fallback.py（`pa.subprocess.run` monkeypatch 的既有测试 seam）
  - 实测：2026-12-01 feedback 期间 gitee 建成 IKZFC1/IKZFDW，github 报 GraphQL createIssue 403；同一 token REST POST 201 建成 #4800/#4801
- decision_reason: 方案 B（候选链 + 自动回退）叠加“凭据单源”：GREEN 实测表明根因包含 gh 凭据优先级（GH_TOKEN/keyring 压过 GITHUB_ACCESS_TOKEN），故同时在 adapter 写路径把配置令牌钉为 GH_TOKEN；回退链作为纵深防御保留。只换 create 不能解决 comment/close/edit；换 classic PAT 与推荐方式相悖（方案 C 否决）。
- next_action: promote 后由 B2 物化 pre-tests：先写 RED（stub `gh` 复现 GraphQL 403 → 当前实现 PARTIAL/失败），再实现候选链，GREEN 断言顺序、回退、used-strategy、标签一致性与幂等。
- revisit_trigger: GitHub REST 提供 issue 删除端点；或 adapter 引入 GitHub App token 原生通道；或采用“直接 HTTP”第三层候选。
- non_goals:
  - Gitee handler 不改（纯 REST，无此问题）。
  - `delete_issue` 保持 GraphQL-only（REST 无对应端点），仅要求错误信息显式说明。
  - 第三层“直接 HTTP”候选本轮不实现，候选链结构留位。
- acceptance_criteria:
  - AC-1（create 回退 + 顺序）：stub 使 `gh issue create` 返回 GraphQL 权限错误、`gh api --method POST repos/{repo}/issues` 返回 201 时，`create_issue` 返回 `status=created`、`strategy=rest`，调用序列为 `graphql → rest`；同 stub 让 GraphQL 成功时 `strategy=graphql` 且 REST 候选调用次数为 0。
  - AC-2（全失败聚合）：两条候选都失败时返回 `status=error`，`error` 同时包含 `graphql:` 与 `rest:` 两段原因；不得翻译成成功。
  - AC-3（全部写动作）：`add_comment` / `close_issue` / `update_issue` 各自具备同一候选链；stub 使 GraphQL 403、REST 成功时回执 `strategy=rest`，且调用顺序断言 `graphql → rest`。
  - AC-4（不确定失败先查重·命中）：stub 使 GraphQL 超时/5xx；REST 查重请求必须与既有身份契约一致：REST GET `repos/{repo}/issues?state=all&per_page=50`，匹配器复用 identity 前缀正则 `^\[(?:RAW|I)-{key}(-[A-Z])?\]`（platform-adapter.py:48；与 `search_raw_issue` 的 `--state all` 对齐，不新造第二套匹配语义）。命中时**不发出任何创建请求**，返回 `status=existing`、`strategy=dedupe`、既有 `number`/`url`；创建候选调用次数为 0，查重调用序列为 1 次 GET。
  - AC-5（不确定失败先查重·未命中）：同上 stub 与同一 state/正则（查重 GET 调用次数 = 1）但查重为空 → 恰好 1 次 REST 创建；返回 `status=created`、`strategy=rest`。
  - AC-6（权限类不查重）：stub 使 GraphQL 403 → 直接 REST 创建，查重调用次数为 0（权限错误确定未创建）。
  - AC-7（标签一致性）：REST 建单路径先对缺失标签 `POST /repos/{repo}/labels`（422 已存在忽略），建单后回读 labels 集合 == 请求集合；GraphQL 成功路径行为不变（既有 `ensure_github_labels` 逻辑保留）。断言 GitHub 侧不再静默丢标签。
  - AC-8（CLI 级端到端·GitHub）：测试经 bash 调用 adapter 的真实 CLI 入口 `issue-write-one github create`（issue-sync 使用的同一实现；GitHub 侧可 PATH stub），PATH 前置带 shebang 的 `gh` stub（由 bash 解析执行，Windows 证据走同一 bash 路径）。GraphQL 403 + REST 201 场景：rc=0 且输出/回执含 `strategy=rest`；GraphQL 与 REST 均失败场景：rc≠0 且输出同时含 `graphql:` 与 `rest:` 原因。gitee 传输为 urllib、CLI 级无法离线 stub，**双平台 created 的端到端断言由 AT-006 真实探针覆盖**（真实 Gitee API）。
  - AC-9（真实 PAT 现场证据，GREEN 实测后修订）：默认环境（credentials.env 的 GITHUB_ACCESS_TOKEN，由 adapter 钉为 GH_TOKEN）下，真实 `freely feedback` 探针双平台 created，GitHub 回执 `strategy` 可观测（graphql 或 rest 均可）；探针以 `[PROBE-adapter-rest-fallback]` 标注，经 adapter CLI close + 注释清理（GitHub REST 无删除端点）。回退分支（graphql 403 → rest 成功）由 AT-001..005 的 stub 固定，不依赖环境里存在“弱令牌”。无凭据环境时记 SKIP + 理由（不打印密钥）。
  - AC-10（delete 可审计）：`delete_issue` 仍只走 GraphQL；其错误信息必须逐字包含固定标记 `REST fallback unavailable for delete: no GitHub REST endpoint`，且 delete 路径的 REST 候选调用次数为 0（stub 断言），不得被候选链吞掉。
  - AC-11（不回归）：`test-platform-sync-entrypoint.py`、`test-issue-sync-modules.py`、`test-single-platform-materialize.py`、`test-issue-sync-batch-closeout.py`、`test-platform-adapter-github-rest-fallback.py` 全绿；station `bin/test-all --ci` rc=0（known-broken 按 develop 实测记录，不硬编码 598）。
- promotion_gate: 独立 acceptance review 通过；RED（当前代码在 stub 下失败）与 GREEN（回退成功 + used-strategy）可复跑。
- open_questions:
  - 查重窗口：REST GET `repos/{repo}/issues?state=all&per_page=50` + identity 正则 `^\[(?:RAW|I)-{key}(-[A-Z])?\]`（与 `search_raw_issue` 的 `--state all` 同一语义）；issue 体量大时的成本可接受（单次 REST 调用）。
  - 既有 GitHub `add_label` 缺口（标签更新）不在本 candidate 范围，仅确保 create 时标签落地。
- acceptance_reviews:
  - round: 1
    reviewer: general-purpose subagent
    verdict: fail
    summary: 必修 6 条：AC 缺 CLI 级端到端与真实 PAT 证据；AC-6 前提错误（GitHub REST 不自动建标签，须 bootstrap+回读）；AC-1/3 需钉调用顺序与“GraphQL 成功时 REST 零调用”及 used-strategy 可观测；AC-4 查重范围/返回字段未钉死；delete 排除不可审计且应引用既有 `pa.subprocess.run` stub seam；brainstorms 缺 B0/§0.1 结构。
  - round: 2
    reviewer: general-purpose subagent
    verdict: fail
    summary: #2/#3/#6 已闭环；剩 #1（AC-9 与 AC-10 自相矛盾：REST 无删除端点，且缺“无细粒度 PAT”的替代分支）、#4（查重请求/匹配器须与 identity 契约 `^\[(?:RAW|I)-{key}(-[A-Z])?\]` 及 `state=all` 对齐）、#5（AC-10 须钉固定错误标记与 REST 零调用）；另 AC-8 未断言 gitee、Windows 上 shebang stub 须经 bash 执行。
  - round: 3
    reviewer: general-purpose subagent
    verdict: fail
    summary: 剩 4 条：brainstorms/open_questions 与 AC-4 的查重契约不一致；AC-9(b) 存在“下次真实 feedback”逃逸；AC-9(a) 回读未钉；AC-5 未钉查重 GET 次数。均已修正。
  - round: 4
    reviewer: general-purpose subagent
    verdict: pass
    summary: 4 条全部闭环，无新漏洞；仅提示 brainstorms:83 的 AC 编号笔误（AC-6→AC-7），已修正。
