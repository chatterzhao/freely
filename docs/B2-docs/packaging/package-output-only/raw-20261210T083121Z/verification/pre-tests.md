# Pre-Tests: I-20261210T083121Z-A
- issue_id: I-20261210T083121Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 占位写入 OUTPUT 而非源码树；allowlist 分支无 src 写入和 cp
- acceptance_target: raw 期望：打包不污染源码树
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 静态解析 bin/freely-package 的 allowlist 分支：占位目标为 $dst、无 $src 写入、无 cp；bash -n 通过
- target_environment: fix/raw-20261210T083121Z-package-output-only
- required_evidence: 四 OK + bash -n
- evidence_level: integration
- artifact_ref: docs/B2-docs/packaging/package-output-only/raw-20261210T083121Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-package-placeholder-output-only.py
- expected_output: SUMMARY: 4 ok, 0 failed
- expected_RED_output: FAIL placeholder written to OUTPUT
- actual_RED_output: FAIL placeholder written to OUTPUT
- evidence_file: docs/B2-docs/packaging/package-output-only/raw-20261210T083121Z/verification/test-evidence/acceptance-1.log
- actual_output: SUMMARY: 4 ok, 0 failed
- red-green-status: green
- status: passed
- red_how: fix — 先算 dst=$OUTPUT/$line，直接写占位到 dst，删 cp 与 src 写入。

## Unit
- acceptance_target: 写入目标结构断言
- testing_layer: unit
- target_environment: fix/raw-20261210T083121Z-package-output-only
- required_evidence: AT-001 四 OK + bash -n
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-package-placeholder-output-only.py 四 OK。

## Integration
- acceptance_target: 打包实测
- testing_layer: integration
- target_environment: test-pre-merge-20261210T083121Z-package-output-only
- required_evidence: test 工位重跑 AT-001 green
- blocker_taxonomy: execution_pending_or_failed
1. test 工位重跑 AT-001 green。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含修复。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本会话多次观察到打包重建源码 .freely；修复为 shell 控制流调整，不依赖平台 token。
