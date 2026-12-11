# Pre-Tests: I-20261210T082916Z-A
- issue_id: I-20261210T082916Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: upsert 保留注释与已有值；write_config_toml 不双写；换行值产出合法 TOML
- acceptance_target: raw 期望：init 不再抹掉模板注释
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 构造带注释的 config.toml，upsert 后断言注释与已有值保留、新键写入且 tomllib 可解析
- target_environment: fix/raw-20261210T082916Z-config-upsert-preserve
- required_evidence: 五 OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/config-upsert-preserve/raw-20261210T082916Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-config-upsert-preserves-comments.py
- expected_output: SUMMARY: 5 ok, 0 failed
- expected_RED_output: FAIL header comment preserved
- actual_RED_output: FAIL header comment preserved
- evidence_file: docs/B2-docs/config/config-upsert-preserve/raw-20261210T082916Z/verification/test-evidence/acceptance-1.log
- actual_output: SUMMARY: 5 ok, 0 failed
- red-green-status: green
- status: passed
- red_how: fix — write_config_toml 去重；upsert 原地编辑；_toml_quote 转义控制字符。

## Unit
- acceptance_target: 注释保留断言
- testing_layer: unit
- target_environment: fix/raw-20261210T082916Z-config-upsert-preserve
- required_evidence: AT-001 五 OK
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-config-upsert-preserves-comments.py 五 OK。

## Integration
- acceptance_target: init 实测
- testing_layer: integration
- target_environment: test-pre-merge-20261210T082916Z-config-upsert-preserve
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
- real_environment_reason: 本会话 dogfood init 实测注释被抹；修复为本地 Python 逻辑，不依赖平台 token。
