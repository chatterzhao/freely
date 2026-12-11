# Pre-Tests: meta scaffold --output
- issue_id: I-20261210T135902Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: scaffold --output 直写文件且首行为 ---
- acceptance_target: raw 验收「B2 物化不再手工删首行」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 运行 scaffold linked --output 到临时文件，断言首行为 ---，stdout 无正文
- target_environment: fix/raw-20261210T135902Z-scaffold-banner-stdout
- required_evidence: OK_OUTPUT_FRONTMATTER / OK_STDOUT_CLEAN
- evidence_level: integration
- artifact_ref: docs/B2-docs/command/meta-scaffold/raw-20261210T135902Z/verification/test-evidence/acceptance-1.log
- test_command: bash docs/system/workspace/scripts/tests/unit/check-meta-scaffold-output.sh
- expected_output: OK_OUTPUT_FRONTMATTER / OK_STDOUT_CLEAN
- expected_RED_output: FAIL: --output not supported
- actual_RED_output: FAIL: --output not supported
- actual_output: OK_OUTPUT_FRONTMATTER / OK_STDOUT_CLEAN
- evidence_file: docs/B2-docs/command/meta-scaffold/raw-20261210T135902Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线无 --output；新增后产物纯净。
## Unit
- acceptance_target: --output 断言
- testing_layer: unit
- target_environment: fix/raw-20261210T135902Z-scaffold-banner-stdout
- required_evidence: AT-001 输出
- blocker_taxonomy: execution_pending_or_failed
1. `bash docs/system/workspace/scripts/tests/unit/check-meta-scaffold-output.sh` 全绿。
## Integration
- acceptance_target: CLI 直写链路
- testing_layer: integration
- target_environment: test-pre-merge-20261210T135902Z-scaffold-banner-stdout
- required_evidence: AT-001 在 test-pre-merge 工位重跑
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 dev green；merge 后重跑。
## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 具备 --output。
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 临时文件直写验证唯一改动面，无外部依赖。
