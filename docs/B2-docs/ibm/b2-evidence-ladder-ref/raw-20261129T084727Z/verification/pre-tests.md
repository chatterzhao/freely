# Pre-Tests: B2 测试阶梯引用路径
- issue_id: I-20261129T084727Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: 三个 reference 引用的本地 PRD 路径存在
- acceptance_target: 引用路径 resolve 到现有文件
- testing_layer: integration
- target_environment: test-pre-merge-20261129T084727Z-b2-evidence-ladder-ref
- required_evidence: 三文件引用的路径均存在
- evidence_level: integration
- artifact_ref: docs/B2-docs/ibm/b2-evidence-ladder-ref/raw-20261129T084727Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-b2-evidence-ladder-refs.py at-001
- expected_output: PASS at-001: all B2 ladder references resolve
- expected_RED_output: FAIL at-001: referenced path does not exist
- actual_RED_output: FAIL at-001: referenced path does not exist (testing-evidence-ladder/...)
- actual_output: PASS at-001: all B2 ladder references resolve
- evidence_file: docs/B2-docs/ibm/b2-evidence-ladder-ref/raw-20261129T084727Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前引用路径 `docs/B2-docs/testing-evidence-ladder/...` 不存在，脚本失败

### acceptance-AT-002
- id: AT-002
- requirement: 目标 prd.md 保留五级 ladder 语义
- acceptance_target: 目标文档含五个等级名
- testing_layer: unit
- target_environment: test-pre-merge-20261129T084727Z-b2-evidence-ladder-ref
- required_evidence: 五级名称全部命中
- evidence_level: integration
- artifact_ref: docs/B2-docs/ibm/b2-evidence-ladder-ref/raw-20261129T084727Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-b2-evidence-ladder-refs.py at-002
- expected_output: PASS at-002: target PRD preserves five-level ladder
- expected_RED_output: (safety guard — 真源未动，修复前后都应通过)
- actual_RED_output: PASS at-002: target PRD preserves five-level ladder
- actual_output: PASS at-002: target PRD preserves five-level ladder
- evidence_file: docs/B2-docs/ibm/b2-evidence-ladder-ref/raw-20261129T084727Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 安全断言：真源 prd.md 未被改动，五级名应始终存在

## Unit
- acceptance_target: 目标 prd.md 五级名存在
- testing_layer: unit
- target_environment: test-pre-merge-20261129T084727Z-b2-evidence-ladder-ref
- required_evidence: AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-b2-evidence-ladder-refs.py at-002`（证据 at-002.log）。

## Integration
- acceptance_target: 三处引用路径可解析
- testing_layer: integration
- target_environment: test-pre-merge-20261129T084727Z-b2-evidence-ladder-ref
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-b2-evidence-ladder-refs.py at-001`（证据 at-001.log）。

## End-to-End
- acceptance_target: B2 agent 能打开声明的证据阶梯真源
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261129T084727Z-b2-evidence-ladder-ref → develop merge chain
- required_evidence: AT-001 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-001 覆盖路径可解析。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实文件系统读取三个 reference 文件与目标 prd.md