# Pre-Tests: 存量 milestone 队列校准
- issue_id: I-20261210T051834Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: --dry-run 输出按 key 的判决依据（证据路径）
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 对已知 key 跑 dry-run，断言输出含证据路径与状态
- target_environment: fix/raw-20261210T051834Z-b1
- required_evidence: OK_DRYRUN_REPORT / OK_EVIDENCE_PATH
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/milestone-calibration/raw-20261210T051834Z/verification/test-evidence/acceptance-1.log
- test_command: bash docs/system/workspace/scripts/tests/unit/check-milestone-calibration.sh
- expected_output: OK_DRYRUN_REPORT / OK_EVIDENCE_PATH
- expected_RED_output: FAIL: no report
- actual_RED_output: FAIL: no report
- actual_output: OK_DRYRUN_REPORT / OK_EVIDENCE_PATH
- evidence_file: docs/B2-docs/runtime/milestone-calibration/raw-20261210T051834Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线无校准脚本；新增后 dry-run 输出可审计报告。

## Unit
- acceptance_target: 脚本断言
- testing_layer: unit
- target_environment: fix/raw-20261210T051834Z-b1
- required_evidence: AT-001 断言输出
- blocker_taxonomy: execution_pending_or_failed
1. `bash docs/system/workspace/scripts/tests/unit/check-milestone-calibration.sh` 全绿。

## Integration
- acceptance_target: 已知实例修正 + 幂等
- testing_layer: integration
- target_environment: test-pre-merge-20261210T051834Z-b1
- required_evidence: AT-001 在 test-pre-merge 工位重跑的证据
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 dev green；merge 到 test-pre-merge 后重跑。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据绑定 HEAD
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后校准结果进入 develop。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 校准只改本地索引且报告留痕；不依赖平台 token，uncertain 项显式保留。
