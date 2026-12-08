# Pre-Tests: manual review 不消耗 ACP 轮次
- issue_id: I-20261129T083825Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: manual 模式不递增 ROUND、不写会话文件、不被 MAX_ROUNDS 阻断
- acceptance_target: 抽取轮次块在 `_acp_available=0`、ROUND=3 时保持 ROUND=3 且 rc=0
- testing_layer: integration
- target_environment: test-pre-merge-20261129T083825Z-manual-review-round-budget
- required_evidence: FINAL_ROUND=3 且会话文件仍 ROUND=3、退出码 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/manual-review-round-budget/raw-20261129T083825Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-manual-review-round-budget.py at-001
- expected_output: PASS at-001: manual review does not advance ACP round
- expected_RED_output: FAIL at-001: manual review advanced ACP round and exited 2
- actual_RED_output: FAIL at-001: manual review advanced ACP round and exited 2
- actual_output: PASS at-001: manual review does not advance ACP round
- evidence_file: docs/B2-docs/command-wrapper/manual-review-round-budget/raw-20261129T083825Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前 manual 也递增到 4 并触发 MAX_ROUNDS exit2，抽取块 rc=2

### acceptance-AT-002
- id: AT-002
- requirement: ACP 运行且超 MAX_ROUNDS 仍 exit 2 升级
- acceptance_target: 抽取轮次块在 `_acp_available=1`、ROUND=3 时 rc=2
- testing_layer: unit
- target_environment: test-pre-merge-20261129T083825Z-manual-review-round-budget
- required_evidence: rc=2 且触发 ESCALATE
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/manual-review-round-budget/raw-20261129T083825Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-manual-review-round-budget.py at-002
- expected_output: PASS at-002: ACP over-budget still escalates
- expected_RED_output: (safety guard — 修复前后都应 rc=2)
- actual_RED_output: PASS at-002: ACP over-budget still escalates
- actual_output: PASS at-002: ACP over-budget still escalates
- evidence_file: docs/B2-docs/command-wrapper/manual-review-round-budget/raw-20261129T083825Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 安全断言：确保修复未削弱 ACP 升级路径

## Unit
- acceptance_target: 抽取轮次块的行为
- testing_layer: unit
- target_environment: test-pre-merge-20261129T083825Z-manual-review-round-budget
- required_evidence: AT-001/AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-manual-review-round-budget.py at-002`，断言 ACP 超限 rc=2（证据 at-002.log）。

## Integration
- acceptance_target: manual 不推进 ACP 轮次
- testing_layer: integration
- target_environment: test-pre-merge-20261129T083825Z-manual-review-round-budget
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-manual-review-round-budget.py at-001`，断言 manual 保持 ROUND 且 rc=0（证据 at-001.log）。

## End-to-End
- acceptance_target: pr-review-guarded manual 路径可反复调用不被阻断
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261129T083825Z-manual-review-round-budget → develop merge chain
- required_evidence: AT-001 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-001 抽取块覆盖 manual 路径，证据 at-001.log。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 bash 执行抽取块与真实会话文件
