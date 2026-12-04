# Pre-Tests: adapter 写路径候选链与自动回退
- issue_id: I-20261201T093053Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: create/comment/close/update 走候选链 `graphql → rest`；GraphQL 成功时 REST 候选零调用；成功回执带 `strategy`
- acceptance_target: AC-1 / AC-3
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: stub 调用序列与 strategy 字段断言日志
- evidence_level: unit
- artifact_ref: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/verification/test-evidence/AT-001-fallback-order.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-write-fallback.py
- expected_output: "summary: all ok（候选顺序、strategy、GraphQL 成功时 REST=0）"
- expected_RED_output: "FAIL：create/comment/close/update 在 GraphQL 403 后直接返回 error（无 REST 回退、无 strategy 字段）"
- actual_RED_output: "AT-RED-pre-fix.log: create fallback FAIL（GraphQL 403 直接返回 error，无 strategy/REST）；基线 3 ok / 17 failed"
- actual_output: "AT-001..005-GREEN.log: create 权限失败回退 REST 且 strategy=rest；调用顺序 graphql→rest；GraphQL 成功时 REST 零调用、strategy=graphql。22 ok / 0 failed"
- evidence_file: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/verification/test-evidence/AT-001..005-GREEN.log
- red-green-status: green
- status: pass
- red_how: 现行 adapter 只有 `gh issue …` 单路径；stub 让 GraphQL 403 即可复现失败（同一脚本 RED/GREEN 都跑）。
- surface_kind: unit
- target_lane: fix
- promotion_gate: develop_merge
- task_refs: T1-T3
- case_design: 断言调用序列而非仅结果，防止“碰巧成功”；另设 GraphQL 成功对照，防止 REST 无条件调用。

### acceptance-2
- id: AT-002
- requirement: 两条候选均失败时返回 error 且 `error` 同时含 `graphql:` 与 `rest:` 原因
- acceptance_target: AC-2
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: 失败回执原文
- evidence_level: unit
- artifact_ref: .../test-evidence/AT-002-aggregate-error.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-write-fallback.py
- expected_output: "ok: aggregated error contains graphql: and rest:"
- expected_RED_output: "FAIL：只有 graphql 原因"
- actual_RED_output: "AT-RED-pre-fix.log: 仅返回 graphql 原因，无 rest 原因"
- actual_output: "AT-001..005-GREEN.log: 两候选均失败时 error 同时包含 graphql: 与 rest: 原因，rc 非 0"
- evidence_file: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/verification/test-evidence/AT-001..005-GREEN.log
- red-green-status: green
- status: pass
- red_how: 现行实现直接返回单条 stderr。
- surface_kind: unit
- target_lane: fix
- promotion_gate: develop_merge
- task_refs: T1
- case_design: 断言不得翻译为成功（status=error 且原因双列）。

### acceptance-3
- id: AT-003
- requirement: 不确定失败先查重（命中→不创建、strategy=dedupe；未命中→1 次 REST 创建）；权限失败不查重；delete 保持 GraphQL-only 且错误含固定标记、REST 候选零调用
- acceptance_target: AC-4 / AC-5 / AC-6 / AC-10
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: 调用计数与回执字段
- evidence_level: unit
- artifact_ref: .../test-evidence/AT-003-idempotent-delete.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-write-fallback.py
- expected_output: "ok: dedupe hit/miss, permission no-dedupe, delete marker"
- expected_RED_output: "FAIL：无查重、无 dedupe、delete 无标记"
- actual_RED_output: "AT-RED-pre-fix.log: ambiguous 场景无查重（gets=0/creates=0 且失败）；delete 无 GraphQL-only 标记"
- actual_output: "AT-001..005-GREEN.log: dedupe hit/miss、permission 不查重、delete 固定标记且 REST 零调用全部 ok"
- evidence_file: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/verification/test-evidence/AT-001..005-GREEN.log
- red-green-status: green
- status: pass
- red_how: 现行 create 无查重概念。
- surface_kind: unit
- target_lane: fix
- promotion_gate: develop_merge
- task_refs: T2-T3
- case_design: 查重契约与 identity 正则 `^\[(?:RAW|I)-{key}(-[A-Z])?\]`、`state=all&per_page=50` 对齐。

### acceptance-4
- id: AT-004
- requirement: REST 建单路径先对缺失标签 `POST /labels`（422 忽略），建单后回读 labels 集合与请求一致
- acceptance_target: AC-7
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: stub 调用序列 + 回读断言
- evidence_level: unit
- artifact_ref: .../test-evidence/AT-004-label-parity.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-write-fallback.py
- expected_output: "ok: label bootstrap + read-back set equality"
- expected_RED_output: "FAIL：REST 路径无标签处理（或回读集合不一致）"
- actual_RED_output: "AT-RED-pre-fix.log: REST 标签 bootstrap 调用 0 次，回读 labels=None"
- actual_output: "AT-001..005-GREEN.log: REST 路径对每个标签执行 POST /labels（2 次），建单后 GET 回读且 labels 集合与请求一致"
- evidence_file: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/verification/test-evidence/AT-001..005-GREEN.log
- red-green-status: green
- status: pass
- red_how: 现行实现只有 GraphQL 失败后 bootstrap，无 REST 标签路径。
- surface_kind: unit
- target_lane: fix
- promotion_gate: develop_merge
- task_refs: T2
- case_design: 断言 422 已存在标签不阻塞；集合相等而非“包含”。

### acceptance-5
- id: AT-005
- requirement: CLI 级端到端（GitHub）：bash 调用 `issue-write-one github create`，PATH 前置 `gh` stub；GraphQL 403+REST 201 → rc=0 且含 `strategy=rest`；双失败 → rc≠0 且含两条原因。双平台 created 由 AT-006 真实探针覆盖（gitee 传输为 urllib，离线 CLI 不可 stub）
- acceptance_target: AC-8
- testing_layer: integration
- target_environment: fix worktree（Windows 经 bash 执行 stub）
- required_evidence: CLI 输出与 rc
- evidence_level: integration
- artifact_ref: .../test-evidence/AT-005-cli-e2e.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-adapter-write-fallback.py --cli
- expected_output: "ok: rc=0 used-strategy=rest both platforms; ok: rc=3 partial with graphql:/rest:"
- expected_RED_output: "FAIL：rc=3（github 失败）且无 used-strategy"
- actual_RED_output: "AT-RED-pre-fix.log: CLI rc=3（github 失败），无 used-strategy"
- actual_output: "AT-001..005-GREEN.log: CLI 经真实入口 rc=0 且 strategy=rest；两候选均失败时 rc≠0 并同时列出 graphql:/rest: 原因"
- evidence_file: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/verification/test-evidence/AT-001..005-GREEN.log
- red-green-status: green
- status: pass
- red_how: 真实反馈路径（2026-12-01）已复现 PARTIAL；stub 版可离线复跑。
- surface_kind: integration
- target_lane: fix
- promotion_gate: develop_merge
- task_refs: T4
- case_design: stub 必须经 bash 解析（shebang），避免 Windows CreateProcess 限制；断言双平台而非仅 github。

### acceptance-6
- id: AT-006
- requirement: station `bin/test-all --ci` rc=0；真实 PAT 探针（默认环境、adapter 钉 GH_TOKEN=GITHUB_ACCESS_TOKEN）：双平台 created、GitHub `strategy` 可观测；探针 close+注释清理；无凭据时显式 SKIP+理由
- acceptance_target: AC-9 / AC-11
- testing_layer: real-environment
- target_environment: test-pre-merge station（Windows）+ 真实 GitHub
- required_evidence: test-gate 证据 + 探针创建/回读/关闭日志（脱敏）
- evidence_level: integration
- artifact_ref: .../test-evidence/AT-006-station-and-probe.log
- test_command: freely test-gate run --worktree <station> --command "bin/test-all --ci"
- expected_output: "test-gate completed / exit 0；探针 created via strategy=rest，回读命中，已 close"
- expected_RED_output: "修复前 feedback PARTIAL（GraphQL 403）"
- actual_RED_output: "2026-12-01 feedback：gitee IKZFC1/IKZFDW created，github GraphQL createIssue 403；REST 201 建成 #4800/#4801"
- actual_output: "station test-gate 记录 completed/exit 0（HEAD 377c5a124）；真实 PAT 探针在 aa8c9e2df 仍为 PARTIAL（graphql 403 + rest gh 403），后续 53e47d42d 已把 GH_TOKEN 钉到 GITHUB_ACCESS_TOKEN，但尚未用真实 PAT 复验。AT-006 暂不判 green。"
- evidence_file: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/verification/test-evidence/AT-006-probe-create.log
- red-green-status: red
- status: in_progress
- red_how: 真实环境实测（已有 PARTIAL 记录）；GREEN 用真实 PAT 探针复验。
- surface_kind: end_to_end
- target_lane: premerge
- promotion_gate: develop_merge
- task_refs: T5
- case_design: 探针标注 `[PROBE-…]` 且只 close 不删除（REST 无删除端点）；断言回读而非只看回执。

## Unit

- acceptance_target: AT-001..AT-004
- test_tasks:
  1. 新建 `docs/system/workspace/scripts/tests/test-platform-adapter-write-fallback.py`（unit 模式复用 `pa.subprocess.run` monkeypatch seam）。
  2. stub 覆盖：GraphQL 403 / 超时 / 5xx / 成功四种。
  3. 断言调用序列、调用计数、回执 strategy/status/error。

## Integration

- acceptance_target: AT-005
- test_tasks:
  1. 同一测试文件 `--cli` 模式：临时 git 仓 + PATH gh stub（bash shebang）+ `bin/issue-sync create`
  2. 断言 rc 与输出（双平台、used-strategy、双原因）。

## End-to-End

- acceptance_target: AT-006
- test_tasks:
  1. station `freely test-gate run`（69 个 CI_CORE）。
  2. 真实 PAT 探针：feedback/issue-sync create → 回读 → close + 注释。
