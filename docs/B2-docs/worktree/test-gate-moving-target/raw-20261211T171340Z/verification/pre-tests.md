# Pre-Tests: test-gate docs-only tolerance
- issue_id: I-20261211T171340Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: docs-only 上游 delta 容忍 + 代码 delta fail-closed
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-test-gate-upstream-alignment.py（stale 阻塞/docs-only 放行/调用序）
- target_environment: fix/raw-20261211T171340Z-test-gate-moving-target
- required_evidence: 3 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/test-gate-moving-target/raw-20261211T171340Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-gate-upstream-alignment.py
- expected_output: OK
- actual_output: 3 ok/0 failed
- actual_RED_output: 修复前 _assert_upstream_aligned 对 behind>0 一律 FAILED；新增 docs-only 用例在旧实现上 assertEqual(returncode,0) 失败（FAILED 1/3），证据 HEAD 反复过期。
- evidence_file: docs/B2-docs/worktree/test-gate-moving-target/raw-20261211T171340Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 旧实现严格相等，docs-only 用例 RED fail
### acceptance-2
- id: AT-002
- requirement: fail-closed 契约回归不破
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: test-gate-fail-closed（33 checks）
- target_environment: fix/raw-20261211T171340Z-test-gate-moving-target
- required_evidence: PASS 33 checks
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/test-gate-moving-target/raw-20261211T171340Z/verification/test-evidence/at-002.log
- test_command: bash docs/system/workspace/scripts/tests/test-gate-fail-closed
- expected_output: PASS
- actual_output: PASS 33 checks, 0 failed
- evidence_file: docs/B2-docs/worktree/test-gate-moving-target/raw-20261211T171340Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: docs-only 容忍 + fail-closed
- testing_layer: unit
- target_environment: fix/raw-20261211T171340Z-test-gate-moving-target
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-test-gate-upstream-alignment.py
## Integration
- acceptance_target: fail-closed 回归
- testing_layer: integration
- target_environment: fix/raw-20261211T171340Z-test-gate-moving-target
- required_evidence: 33 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-gate-fail-closed
## End-to-End
- acceptance_target: 并行推送下 wt-close 可收口
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T171340Z-test-gate-moving-target
- required_evidence: docs-only 不阻塞
- blocker_taxonomy: execution_pending_or_failed
1. docs-only 用例模拟上游推进
## Real-Environment
- real_environment_status: pass
- real_environment_reason: git init/clone/push 真实模拟上游推进，fail-closed 与容忍均真实执行
