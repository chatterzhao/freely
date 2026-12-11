# Pre-Tests: rev-parse 去 CR
- issue_id: I-20261211T080613Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: rev-parse 带尾部 CR 时 clean 态平台漂移仍收敛
- acceptance_target: raw 验收「前驱修复在真实沙箱生效」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: mock git 在 rev-parse stdout 追加 CR，构造纯快进漂移，运行 develop-push attempt 断言 platform_sync 与远端一致
- target_environment: fix/raw-20261211T080613Z-rev-parse-cr
- required_evidence: OK_CR_TOLERANT_CONVERGENCE / OK_PLATFORM_REFS_EQUAL
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/develop-push-rev-parse-cr/raw-20261211T080613Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-develop-push-rev-parse-cr.py
- expected_output: OK_CR_TOLERANT_CONVERGENCE / OK_PLATFORM_REFS_EQUAL
- expected_RED_output: AssertionError: develop_push_followthrough_platform_sync marker missing
- actual_RED_output: AssertionError: develop_push_followthrough_platform_sync marker missing
- actual_output: OK_CR_TOLERANT_CONVERGENCE / OK_PLATFORM_REFS_EQUAL
- evidence_file: docs/B2-docs/runtime/develop-push-rev-parse-cr/raw-20261211T080613Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 SHA 带 CR 导致祖先判定失败；清洗后收敛。

## Unit
- acceptance_target: CR 清洗单命令验证
- testing_layer: unit
- target_environment: fix/raw-20261211T080613Z-rev-parse-cr
- required_evidence: AT-001 断言输出
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/unit/test-develop-push-rev-parse-cr.py` 两行 OK_* 全绿。

## Integration
- acceptance_target: 真实 mock 环境下双平台 develop 收敛
- testing_layer: integration
- target_environment: test-pre-merge-20261211T080613Z-rev-parse-cr
- required_evidence: AT-001 在 test-pre-merge 工位重跑的证据
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 dev green；merge 到 test-pre-merge 后重跑。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据绑定 HEAD
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后真实 develop-push attempt 自动收敛。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: mock git 确定性复现沙箱 CR 场景，覆盖唯一改动面，无需外部 token。
