# Pre-Tests: GitHub raw 搜索传输健壮性
- issue_id: I-20261207T055200Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: GraphQL 传输失败时回退 REST 并返回命中 issue
- acceptance_target: raw issue 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261207T055200Z-github-search-transport-gate
- required_evidence: unittest 4 项全通过，输出 OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1,S2
- case_design: stub `pa.subprocess.run`，GraphQL rc=1 + TLS timeout，REST 返回含 raw key 的 issue
- artifact_ref: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-search-transport-fallback.py -v
- expected_output: |
  test_graphql_transport_error_falls_back_to_rest ... ok
  OK
- expected_RED_output: |
  AssertionError: [] is not a dict —— 当前实现在 GraphQL rc≠0 时返回空 matches
- actual_RED_output: |
  FAIL: test_graphql_transport_error_falls_back_to_rest — 当前实现在 GraphQL rc≠0 时返回空 matches，没有 REST 回退
- actual_output: |
  test_graphql_transport_error_falls_back_to_rest ... ok / OK
- evidence_file: verification/test-evidence/red-all.log → green-all.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 用 stub 复现 TLS 超时被判为空 matches；当前代码必失败。

### acceptance-2
- id: AT-002
- requirement: GraphQL 与 REST 均传输失败时 search_raw_issue 返回 None
- acceptance_target: raw issue 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261207T055200Z-github-search-transport-gate
- required_evidence: unittest `test_both_transports_fail_returns_none` ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1,S2
- case_design: stub 两个传输都 rc=1，断言返回 None
- artifact_ref: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-search-transport-fallback.py -v
- expected_output: |
  test_both_transports_fail_returns_none ... ok
  OK
- expected_RED_output: |
  AssertionError: {'matches': []} is not None —— 当前实现伪造确认缺失
- actual_RED_output: |
  FAIL: test_both_transports_fail_returns_none — {'matches': []} is not None
- actual_output: |
  test_both_transports_fail_returns_none ... ok / OK
- evidence_file: verification/test-evidence/red-all.log → green-all.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — stub 双失败，当前返回空 matches，断言 None 必失败。

### acceptance-3
- id: AT-003
- requirement: REST 确认空结果保持空 matches；_discover_one 分类 unknown/missing 不变
- acceptance_target: raw issue 期望 3 + 门禁语义不回归
- testing_layer: integration
- target_environment: test-pre-merge-20261207T055200Z-github-search-transport-gate
- required_evidence: unittest 另两项 ok
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: REST 空数组 → 空 matches；_discover_one 对 None→unknown、空 matches→missing
- artifact_ref: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-search-transport-fallback.py -v
- expected_output: |
  test_verified_empty_rest_returns_empty_matches ... ok
  test_discover_one_classifies_transport_vs_verified_absence ... ok
  OK
- expected_RED_output: |
  当前实现对 REST 空结果返回空 matches（该项可能 PASS），但双失败项失败；RED 由 AT-001/AT-002 承担
- actual_RED_output: |
  基线：两项语义守卫在当前代码上通过（REST 空→空 matches、分类逻辑本身正确）
- actual_output: |
  test_verified_empty_rest_returns_empty_matches ... ok
  test_discover_one_classifies_transport_vs_verified_absence ... ok / OK
- evidence_file: verification/test-evidence/green-all.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 语义守卫；RED 由 AT-001/AT-002 承担。

### acceptance-4
- id: AT-004
- requirement: 既有 adapter 回归测试不退化
- acceptance_target: raw issue 期望 5
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T055200Z-github-search-transport-gate
- required_evidence: 既有 REST fallback 测试与 identity 测试全绿
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 运行既有 test-platform-adapter-github-rest-fallback.py 与 test-platform-adapter-raw-identity.py
- artifact_ref: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/verification/test-evidence/at-004.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-github-rest-fallback.py &&
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-raw-identity.py
- expected_output: |
  OK
  OK
- expected_RED_output: |
  基线回归（不要求 RED）
- actual_RED_output: |
  基线：既有两测试当前即通过
- actual_output: |
  test-platform-adapter-github-rest-fallback.py: OK (2 tests)
  test-platform-adapter-raw-identity.py: OK (4 tests)
- evidence_file: verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-001: 运行 stub 单测，验证 GraphQL 失败→REST 命中。
2. AT-002: 运行 stub 单测，验证双失败→None。
- acceptance_target: search_raw_issue 传输语义
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 两项 unittest ok
- blocker_taxonomy: execution_pending_or_failed

## Integration
1. AT-003: 验证 REST 空结果→空 matches，_discover_one 分类 unknown/missing。
- acceptance_target: 门禁分类语义
- testing_layer: integration
- target_environment: test-pre-merge-20261207T055200Z-github-search-transport-gate
- required_evidence: unittest ok
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
1. AT-004: 运行既有 adapter 回归测试。
- acceptance_target: 既有 adapter 能力不回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T055200Z-github-search-transport-gate
- required_evidence: 既有测试 OK
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本轮为纯 Python stub 单测 + 既有回归，不需真实网络；真实平台的传输抖动由 AT-001/AT-002 的 stub 精确覆盖。
