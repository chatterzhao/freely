# Pre-Tests: milestone-close exec bit
- issue_id: I-20261210T142020Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: bin/milestone-close 索引模式为 100755
- acceptance_target: raw 期望「将索引模式改为 100755 并提交」
- testing_layer: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: git ls-files -s bin/milestone-close 断言模式 100755
- target_environment: test-pre-merge-20261210T142020Z-milestone-close-exec-bit
- required_evidence: T1 PASS
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/command-dispatch/raw-20261210T142020Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-milestone-close-exec-bit.py
- expected_output: 2/2 passed
- expected_RED_output: T1 FAIL — mode 100644
- actual_RED_output: T1 FAIL mode 100644；T2 FAIL 直接 exec；0/2 passed
- actual_output: T1 PASS index 100755；T2 PASS wrapper exec bash；2/2 passed
- evidence_file: docs/B2-docs/runtime/command-dispatch/raw-20261210T142020Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 基线 git index 模式 100644，断言 FAIL

### acceptance-2
- id: AT-002
- requirement: bin/freely 用 bash 调用 milestone-close（不依赖执行位）
- acceptance_target: raw 期望「更稳妥：wrapper 用 bash 调用」
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 读取 bin/freely 断言 milestone-close 分发使用 exec bash
- target_environment: test-pre-merge-20261210T142020Z-milestone-close-exec-bit
- required_evidence: T2 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/command-dispatch/raw-20261210T142020Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-milestone-close-exec-bit.py
- expected_output: T2 PASS
- expected_RED_output: T2 FAIL — 基线 exec 直接调用
- actual_RED_output: T1 FAIL mode 100644；T2 FAIL 直接 exec；0/2 passed
- actual_output: T1 PASS index 100755；T2 PASS wrapper exec bash；2/2 passed
- evidence_file: docs/B2-docs/runtime/command-dispatch/raw-20261210T142020Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 基线直接 exec，断言 bash 调用 FAIL

## Unit
- acceptance_target: 索引模式字符串
- testing_layer: unit
- target_environment: fix/raw-20261210T142020Z-milestone-close-exec-bit
- required_evidence: T1 PASS
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-milestone-close-exec-bit.py

## Integration
- acceptance_target: wrapper 调用方式
- testing_layer: integration
- target_environment: test-pre-merge-20261210T142020Z-milestone-close-exec-bit
- required_evidence: 2/2 PASS
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行同一脚本

## End-to-End
- acceptance_target: 合并链
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. guarded PR/merge 收据

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 git index 模式与 wrapper 源码
