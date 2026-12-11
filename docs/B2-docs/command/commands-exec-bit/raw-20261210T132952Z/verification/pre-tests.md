# Pre-Tests: bin/commands 执行位
- issue_id: I-20261210T132952Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: bin/commands git 模式 100755 且 freely commands 退出 0
- acceptance_target: raw 验收「干净 clone 命令可用」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: git ls-tree 检查模式，运行 freely commands 检查退出码
- target_environment: fix/raw-20261210T132952Z-commands-exec-bit
- required_evidence: OK_MODE_100755 / OK_COMMAND_EXIT_0
- evidence_level: integration
- artifact_ref: docs/B2-docs/command/commands-exec-bit/raw-20261210T132952Z/verification/test-evidence/acceptance-1.log
- test_command: bash docs/system/workspace/scripts/tests/unit/check-commands-exec-bit.sh
- expected_output: OK_MODE_100755 / OK_COMMAND_EXIT_0
- expected_RED_output: FAIL: mode 100644
- actual_RED_output: FAIL: mode 100644
- actual_output: OK_MODE_100755 / OK_COMMAND_EXIT_0
- evidence_file: docs/B2-docs/command/commands-exec-bit/raw-20261210T132952Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 100644；update-index --chmod=+x 后 100755。
## Unit
- acceptance_target: 模式与退出码
- testing_layer: unit
- target_environment: fix/raw-20261210T132952Z-commands-exec-bit
- required_evidence: AT-001 输出
- blocker_taxonomy: execution_pending_or_failed
1. `bash docs/system/workspace/scripts/tests/unit/check-commands-exec-bit.sh` 全绿。
## Integration
- acceptance_target: 命令执行
- testing_layer: integration
- target_environment: test-pre-merge-20261210T132952Z-commands-exec-bit
- required_evidence: AT-001 在 test-pre-merge 工位重跑
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 dev green；merge 后重跑。
## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 模式修正。
## Real-Environment
- real_environment_status: pass
- real_environment_reason: git 模式与命令退出码可本地验证，无外部依赖。
