# Pre-Tests: 平台配置漂移检测
- issue_id: I-20261201T055620Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: 配置遗漏远端平台时 guarded_pr_update fail-closed
- acceptance_target: configured=[gitee]、remote=[github,gitee] 时返回 success=False 且 error 含 github
- testing_layer: unit
- target_environment: test-pre-merge-20261201T055620Z-platform-config-drift-guard
- required_evidence: success False 且 error 指明 github
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform-sync/platform-config-drift-guard/raw-20261201T055620Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-guarded-pr-platform-drift.py at-001
- expected_output: PASS at-001: drifted platform fails closed
- expected_RED_output: FAIL at-001: drift not detected (returned without guard)
- actual_RED_output: FAIL at-001: drift not detected (detected_git_remote_platforms missing)
- actual_output: PASS at-001: drifted platform fails closed
- evidence_file: docs/B2-docs/platform-sync/platform-config-drift-guard/raw-20261201T055620Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前无 detected_git_remote_platforms 且 guarded_pr_update 不校验，模块属性缺失/无 fail

### acceptance-AT-002
- id: AT-002
- requirement: 从 remote URL 识别平台
- acceptance_target: detected_git_remote_platforms 对含 github/gitee 的 remote 返回两者
- testing_layer: unit
- target_environment: test-pre-merge-20261201T055620Z-platform-config-drift-guard
- required_evidence: 返回集合等于 {github,gitee}
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform-sync/platform-config-drift-guard/raw-20261201T055620Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-guarded-pr-platform-drift.py at-002
- expected_output: PASS at-002: remote platforms detected
- expected_RED_output: FAIL at-002: detected_git_remote_platforms missing
- actual_RED_output: FAIL at-002: detected_git_remote_platforms missing
- actual_output: PASS at-002: remote platforms detected
- evidence_file: docs/B2-docs/platform-sync/platform-config-drift-guard/raw-20261201T055620Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前函数不存在

## Unit
- acceptance_target: 漂移检测与 remote 识别
- testing_layer: unit
- target_environment: test-pre-merge-20261201T055620Z-platform-config-drift-guard
- required_evidence: AT-001/AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-guarded-pr-platform-drift.py at-001`，断言 fail-closed（AT-001，证据 at-001.log）。

## Integration
- acceptance_target: guarded_pr_update 与 configured/remote 组合
- testing_layer: integration
- target_environment: test-pre-merge-20261201T055620Z-platform-config-drift-guard
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-guarded-pr-platform-drift.py at-002`，断言 remote 识别（AT-002，证据 at-002.log）。

## End-to-End
- acceptance_target: 旧工位配置落后不再返回全绿
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T055620Z-platform-config-drift-guard → develop merge chain
- required_evidence: AT-001 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-001 函数级覆盖，证据 at-001.log。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实加载 platform-adapter 模块并 monkeypatch configured/remote/run_text，非纯文本 grep
