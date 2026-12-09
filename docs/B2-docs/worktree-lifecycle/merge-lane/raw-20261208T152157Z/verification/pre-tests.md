# Pre-Tests: 专职 pr-merge lane
- issue_id: I-20261208T152157Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: merge lane 配置与 PR 分类核心
- acceptance_target: 多 agent 不抢同一 PR，超时可接管
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 隔离 python
- required_evidence: 3 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/merge-lane/raw-20261208T152157Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-merge-lane.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 3 failed
- actual_RED_output: SUMMARY: 0 ok, 3 failed（基线无 merge_lane）
- actual_output: SUMMARY: 3 ok, 0 failed
- evidence_file: docs/B2-docs/worktree-lifecycle/merge-lane/raw-20261208T152157Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 stop_after 默认值、pickup/skip/takeover_eligible 三分类
- red_how: fix — 基线无模块，必 RED。

## Unit
- acceptance_target: merge lane 分类契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-merge-lane-01.sh

## Integration
- acceptance_target: 分类核心
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-merge-lane.py

## End-to-End
- acceptance_target: 接管走 wt-adopt-pr
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: 不放宽门禁
- blocker_taxonomy: execution_pending_or_failed
1. grep -n 'wt-adopt-pr' docs/B2-docs/worktree-lifecycle/merge-lane/raw-20261208T152157Z/prd.md

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
