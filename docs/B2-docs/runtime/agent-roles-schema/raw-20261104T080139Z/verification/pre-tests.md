# Pre-Tests: agent 角色 schema
- issue_id: I-20261104T080139Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: agent 角色配置通过 schema 校验，缺字段即失败
- acceptance_target: 角色配置有单一 schema 契约
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 隔离 python
- required_evidence: 3 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/agent-roles-schema/raw-20261104T080139Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-agent-roles-schema.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 3 failed
- actual_RED_output: SUMMARY: 0 ok, 3 failed（基线无 schema 与校验器）
- actual_output: SUMMARY: 3 ok, 0 failed
- evidence_file: docs/B2-docs/runtime/agent-roles-schema/raw-20261104T080139Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 schema 存在、校验现有配置 ok、缺字段 fail-closed
- red_how: fix — 基线无能力，必 RED。

## Unit
- acceptance_target: schema 校验契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-agent-roles-schema-01.sh

## Integration
- acceptance_target: 校验器 fail-closed
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-agent-roles-schema.py

## End-to-End
- acceptance_target: 缺字段即失败
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: fail-closed
- blocker_taxonomy: execution_pending_or_failed
1. grep -n 'missing field' docs/system/workspace/scripts/quality/agent_roles_validate.py

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
