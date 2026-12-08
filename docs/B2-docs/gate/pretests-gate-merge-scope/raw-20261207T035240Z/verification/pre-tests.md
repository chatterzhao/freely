# Pre-Tests: pre-commit pretests-gate merge 作用域
- issue_id: I-20261207T035240Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: pretests-gate 调用被 MERGE_HEAD 守卫
- acceptance_target: 源码 pretests-gate --staged-only 前 200 字符内含 MERGE_HEAD 与 else
- testing_layer: unit
- target_environment: test-pre-merge-20261207T035240Z-pretests-gate-merge-scope
- required_evidence: 结构守卫存在
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/pretests-gate-merge-scope/raw-20261207T035240Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pretests-gate-merge-scope.py at-001
- expected_output: PASS pre-commit.sh guards pretests-gate with MERGE_HEAD skip
- expected_RED_output: FAIL pre-commit.sh guards pretests-gate with MERGE_HEAD skip
- actual_RED_output: FAIL pre-commit.sh guards pretests-gate with MERGE_HEAD skip
- actual_output: PASS pre-commit.sh guards pretests-gate with MERGE_HEAD skip
- evidence_file: docs/B2-docs/gate/pretests-gate-merge-scope/raw-20261207T035240Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前调用前无 MERGE_HEAD 守卫

### acceptance-AT-002
- id: AT-002
- requirement: merge 跳过、非 merge 仍跑
- acceptance_target: 抽取 guard 块：MERGE 不写 marker、非 MERGE 写 marker
- testing_layer: integration
- target_environment: test-pre-merge-20261207T035240Z-pretests-gate-merge-scope
- required_evidence: 行为测试两分支符合
- evidence_level: real_env
- artifact_ref: docs/B2-docs/gate/pretests-gate-merge-scope/raw-20261207T035240Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pretests-gate-merge-scope.py at-002
- expected_output: PASS merge completion skips pretests-gate + non-merge commit runs pretests-gate
- expected_RED_output: FAIL guard block found — start marker missing
- actual_RED_output: FAIL guard block found — start marker missing
- actual_output: PASS merge completion skips pretests-gate + non-merge commit runs pretests-gate
- evidence_file: docs/B2-docs/gate/pretests-gate-merge-scope/raw-20261207T035240Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前无 start marker（守卫块不存在），行为测试无法抽取

## Unit
- acceptance_target: 结构守卫存在
- testing_layer: unit
- target_environment: test-pre-merge-20261207T035240Z-pretests-gate-merge-scope
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-pretests-gate-merge-scope.py at-001`（证据 at-001.log）。

## Integration
- acceptance_target: 抽取块行为符合
- testing_layer: integration
- target_environment: test-pre-merge-20261207T035240Z-pretests-gate-merge-scope
- required_evidence: AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-pretests-gate-merge-scope.py at-002`（证据 at-002.log）。

## End-to-End
- acceptance_target: feature merge 不再被外源债务阻断，正常提交仍门禁
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T035240Z-pretests-gate-merge-scope → develop merge chain
- required_evidence: AT-002 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-002 覆盖（真实 bash 执行抽取块 + marker 文件）。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 bash 子进程执行抽取块，marker 文件判定，非 mock