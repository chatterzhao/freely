# Pre-Tests: doing label API
- issue_id: I-20261211T073616Z-A
- owner_issue: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/issues/I-20261211T073616Z-A.md

## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 平台标签事件归一化为 has_doing + labeled_at/removed_at，最新事件优先
- acceptance_target: Gitee operate_logs 与 GitHub timeline 两格式归一化，最近事件决定状态
- testing_layer: unit
- target_environment: fix-raw-20261211T073616Z-doing-label-api
- required_evidence: doing_label_events 与两平台 normalize 函数断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/verification/test-evidence/at-001.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 注入 labeled→unlabeled→labeled 事件序列，断言最新 labeled_at 胜出；两平台格式各测一条。
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-label-api.py DoingLabelApiTest.test_01_label_events_and_normalization
- expected_output: ok
- expected_RED_output: 修复前无 doing_label_api 模块
- actual_output: ok
- evidence_file: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass

### acceptance-2
- id: AT-002
- requirement: 读失败 fail-closed 为 degraded；issue/PR 同构
- acceptance_target: 读异常返回 has_doing=None + degraded=True，绝不为 absence
- testing_layer: unit
- target_environment: fix-raw-20261211T073616Z-doing-label-api
- required_evidence: 注入抛异常 reader，断言 degraded；issue/pr 同事件得到同结果
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/verification/test-evidence/at-002.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: reader 抛 RuntimeError 断言 degraded；同一事件流分别以 issue/pr 调用。
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-label-api.py DoingLabelApiTest.test_02_read_time_fail_closed_and_target_parity
- expected_output: ok
- expected_RED_output: 修复前无 fail-closed 语义
- actual_output: ok
- evidence_file: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass

### acceptance-3
- id: AT-003
- requirement: takeover = release + claim 刷新平台时钟并写审计
- acceptance_target: plan.steps=[release,claim]，审计 JSONL 含 raw_key/action=takeover
- testing_layer: unit
- target_environment: fix-raw-20261211T073616Z-doing-label-api
- required_evidence: takeover_plan 与 audit_takeover 断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/verification/test-evidence/at-003.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 断言两步计划；临时目录审计记录可 JSON 解析且字段齐全。
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-label-api.py DoingLabelApiTest.test_03_takeover_refreshes_clock
- expected_output: ok
- expected_RED_output: 修复前无接管原语
- actual_output: ok
- evidence_file: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass

### acceptance-4
- id: AT-004
- requirement: doing_since 生产者输出最新时间并跳过 degraded
- acceptance_target: 两平台时间取 max；degraded 平台被跳过
- testing_layer: unit
- target_environment: fix-raw-20261211T073616Z-doing-label-api
- required_evidence: doing_since 断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/verification/test-evidence/at-004.log
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- case_design: 两平台不同时间取 max；将一平台标记 degraded 后断言回退到另一平台。
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-label-api.py DoingLabelApiTest.test_04_doing_since_producer
- expected_output: ok
- expected_RED_output: 修复前无 doing_since 生产者
- actual_output: ok
- evidence_file: docs/B2-docs/platform/doing-label-api/raw-20261211T073616Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass

## Unit
- acceptance_target: 四条纯判据
- testing_layer: unit
- target_environment: feature-local
- required_evidence: test-doing-label-api.py 4/4 OK
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. python3 docs/system/workspace/scripts/tests/test-doing-label-api.py → Ran 4 tests, OK。

## Integration
- acceptance_target: CLI 入口可用且 fail-closed
- testing_layer: integration
- target_environment: feature-local
- required_evidence: platform-adapter doing-api 读失败返回 degraded JSON
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. python3 platform-adapter.py doing-api read --platform github --number 5394 → degraded JSON（无凭证时不伪造 absence）。

## End-to-End
- acceptance_target: freely doing-api / doing-since 在真实工位可用
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: test-gate run 绑定 HEAD rc=0
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. freely test-gate run --worktree <test-pre-merge> --command '<tests>' → rc=0。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 worktree 4/4 OK，CLI fail-closed 实测；test-gate 绑定 test-pre-merge HEAD。
