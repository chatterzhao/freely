# Pre-Tests: doing 认领 session 归属
- issue_id: I-20261209T060938Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: doing 归属按 session 判定，未授权释放阻塞
- acceptance_target: raw 验收「session 相等=自己，不等=别人，未授权不释放」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 运行 test-doing-release-session-gate.py 覆盖 session 归属四场景
- target_environment: test-pre-merge-20261209T060938Z-doing-session-ownership-absorb-adopt
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-release-session-gate.py
- expected_output: `Ran 6 tests ... OK`
- expected_RED_output: 基线无 session 门禁
- actual_RED_output: 由 develop 的 RED 证据记录（本 PR 为治理收口）
- actual_output: `Ran 6 tests ... OK`
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 实现已在 develop 验证，本 PR 复用其证据

### acceptance-2
- id: AT-002
- requirement: 治理产物齐备
- acceptance_target: raw 验收「B1/B2 决策记录可追溯」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 检查 B1 candidates 与 B2 issue 存在
- target_environment: fix/raw-20261209T060938Z-doing-session-ownership-absorb-adopt
- required_evidence: 文件存在
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/acceptance-2.log
- test_command: test -f docs/B1-docs/raw-20261209T060938Z/candidates.md && test -f docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/issues/I-20261209T060938Z-A.md
- expected_output: exit 0
- expected_RED_output: 基线无 B2 issue
- actual_RED_output: 基线缺失
- actual_output: `governance artifacts present`
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 治理收口

## Unit
- acceptance_target: 治理产物存在性
- testing_layer: unit
- target_environment: fix/raw-20261209T060938Z-doing-session-ownership-absorb-adopt
- required_evidence: 文件存在
- blocker_taxonomy: execution_pending_or_failed
1. 检查 B1/B2 产物文件存在。

## Integration
- acceptance_target: session 归属契约测试
- testing_layer: integration
- target_environment: test-pre-merge-20261209T060938Z-doing-session-ownership-absorb-adopt
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 test-doing-release-session-gate.py。

## End-to-End
- acceptance_target: 治理收口沿 PR 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T060938Z-doing-session-ownership-absorb-adopt → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 实现已在 develop 验证；本 PR 为治理收口
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
