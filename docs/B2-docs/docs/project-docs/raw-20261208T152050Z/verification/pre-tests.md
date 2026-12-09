# Pre-Tests: 能力面文档目录
- issue_id: I-20261208T152050Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: docs/project-docs/README.md 存在且含核心入口链接
- acceptance_target: 用户有统一能力入口
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: 1 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/docs/project-docs/raw-20261208T152050Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-project-docs.py
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed
- actual_RED_output: SUMMARY: 0 ok, 1 failed（基线无目录）
- actual_output: SUMMARY: 1 ok, 0 failed
- evidence_file: docs/B2-docs/docs/project-docs/raw-20261208T152050Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 README 存在且含 QUICKSTART/PROJECT_INTENT/skills 链接
- red_how: fix — 基线无目录，必 RED。

## Unit
- acceptance_target: 索引契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-project-docs-01.sh

## Integration
- acceptance_target: 链接有效
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-project-docs.py

## End-to-End
- acceptance_target: 入口可用
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: 文件存在
- blocker_taxonomy: execution_pending_or_failed
1. test -f docs/project-docs/README.md

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
