# Pre-Tests: feedback skipped 状态语义

- issue_id: I-20261211T080419Z-A

## Acceptance Items

### acceptance-at-001
- id: at-001
- requirement: 角色配置下 feedback rc=0
- acceptance_target: 隔离 fixture 真跑 cmd_feedback create
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: stub adapter 返回 primary=created/intake=skipped，捕获 rc 与输出
- target_environment: fix/raw-20261211T080419Z-feedback-skipped-status
- required_evidence: at-001 ok；rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/verification/test-evidence/green-at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-skipped-status.py at-001
- expected_output: `[ok] at-001 ...`；rc=0
- expected_RED_output: [FAIL] AT-001 feedback rc=3
- actual_RED_output: [FAIL] AT-001 feedback rc=3（见 test-evidence/red-at-001.log，rc=1）
- actual_output: `[ok] at-001 ...`；rc=0（见 test-evidence/green-at-001.log）
- evidence_file: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/verification/test-evidence/green-at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 汇总循环把 skipped 计入 _err_count

### acceptance-at-002
- id: at-002
- requirement: skipped 平台不被标为 ERROR
- acceptance_target: 隔离 fixture 真跑 cmd_feedback create
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: stub adapter 返回 primary=created/intake=skipped，捕获 rc 与输出
- target_environment: fix/raw-20261211T080419Z-feedback-skipped-status
- required_evidence: at-002 ok；rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/verification/test-evidence/green-at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-skipped-status.py at-002
- expected_output: `[ok] at-002 ...`；rc=0
- expected_RED_output: [FAIL] AT-002 stderr contains ERROR for intake
- actual_RED_output: [FAIL] AT-002 stderr contains ERROR for intake（见 test-evidence/red-at-002.log，rc=1）
- actual_output: `[ok] at-002 ...`；rc=0（见 test-evidence/green-at-002.log）
- evidence_file: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/verification/test-evidence/green-at-002.log
- red-green-status: green
- status: passed
- red_how: fix — 汇总循环把 skipped 计入 _err_count

### acceptance-at-003
- id: at-003
- requirement: 真实 error 仍导致失败
- acceptance_target: 隔离 fixture 真跑 cmd_feedback create
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: stub adapter 返回 primary=created/intake=skipped，捕获 rc 与输出
- target_environment: fix/raw-20261211T080419Z-feedback-skipped-status
- required_evidence: at-003 ok；rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/verification/test-evidence/green-at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-skipped-status.py at-003
- expected_output: `[ok] at-003 ...`；rc=0
- expected_RED_output: 基线通过（回归保护）
- actual_RED_output: 基线通过（回归保护）（见 test-evidence/red-at-003.log，rc=1）
- actual_output: `[ok] at-003 ...`；rc=0（见 test-evidence/green-at-003.log）
- evidence_file: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/verification/test-evidence/green-at-003.log
- red-green-status: green
- status: passed
- red_how: fix — 汇总循环把 skipped 计入 _err_count

## Unit
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 静态结构（skipped 分类存在）
- testing_layer: unit
- target_environment: fix/raw-20261211T080419Z-feedback-skipped-status
- required_evidence: 测试通过
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-feedback-skipped-status.py`。

## Integration
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 真跑 cmd_feedback + stub adapter
- testing_layer: integration
- target_environment: test-pre-merge-20261211T080419Z-feedback-skipped-status
- required_evidence: 测试通过
1. 在 test 工位运行 `python3 docs/system/workspace/scripts/tests/test-feedback-skipped-status.py all`。

## End-to-End
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: guarded merge receipts
1. 由 guarded PR/merge 收据证明晋级无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: bash 控制流，以隔离 fixture 真跑 + guarded merge 收据为证据
