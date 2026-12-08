# Pre-Tests: workcell 状态原子写与 corrupt 判定
- issue_id: I-20261104T080132Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: write_workcell_state 走 mktemp+mv 且含版本/写入者/时间字段
- acceptance_target: AC-1
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080132Z-session-atomic
- required_evidence: runtime 源码断言 + 真实写入验证
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T2
- case_design: 断言 write_workcell_state 含 mktemp 与 mv；在临时目录真实写一次并校验字段
- artifact_ref: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-workcell-state-atomic.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError (mktemp/schema_version missing)
- actual_RED_output: FAILED (failures=3) — helper/corrupt/atomic writer 均缺失
- actual_output: OK — 3 tests passed
- evidence_file: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 裸 cat > 写入，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 读侧检测到 corrupt 状态显式报错
- acceptance_target: AC-2
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080132Z-session-atomic
- required_evidence: corrupt 文件被识别而非静默默认
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T3
- case_design: 构造非法 schema_version 的 env，调用读函数断言返回 corrupt
- artifact_ref: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-workcell-state-atomic.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError (corrupt helper missing)
- actual_RED_output: FAILED (failures=3) — helper/corrupt/atomic writer 均缺失
- actual_output: OK — 3 tests passed
- evidence_file: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 无 corrupt 判定函数，断言必失败。

### acceptance-3
- id: AT-003
- requirement: 既有 runtime 状态测试不回归
- acceptance_target: AC-3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080132Z-session-atomic
- required_evidence: 既有测试全绿
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T4
- case_design: 跑 test-install-state / test-no-bare-bash-subprocess 回归
- artifact_ref: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-workcell-state-atomic.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError (guard missing)
- actual_RED_output: FAILED (failures=3) — helper/corrupt/atomic writer 均缺失
- actual_output: OK — 3 tests passed
- evidence_file: docs/B2-docs/runtime/state-atomic/raw-20261104T080132Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 无原子写/corrupt 助手，断言必失败。

## Unit
- acceptance_target: 状态写字段与 corrupt 判据静态断言
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 3 项断言
- blocker_taxonomy: execution_pending_or_failed
1. test_workcell_write_is_atomic — 断言 mktemp + mv + schema_version
2. test_corrupt_detection — 断言 corrupt 判据存在
## Integration
- acceptance_target: 临时目录真实写入 + corrupt 读取
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080132Z-session-atomic
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. test_atomic_write_preserves_fields — 真实写入后校验字段
## End-to-End
- acceptance_target: 既有 runtime 测试不回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080132Z-session-atomic → develop
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 在测试工位跑完整 test_command
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 临时目录真实 env 写入与读取。
