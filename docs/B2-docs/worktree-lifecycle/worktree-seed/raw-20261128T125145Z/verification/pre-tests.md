# Pre-Tests: dropped 判定文档的 PR 合法通道
- issue_id: I-20261128T125145Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: Step 0b 判据四象限：dropped+docs 放行、dropped+code 拒绝、absorbed 放行、proposed 拒绝
- acceptance_target: 目标 1-3
- testing_layer: integration
- target_environment: test-pre-merge-20261128T125145Z-dropped-closeout-pr
- required_evidence: develop 基线 RED（phase_gate.py 不存在）→ 工位 GREEN，四象限逐断言
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261128T125145Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-create-dropped-closeout.py
- expected_output: SUMMARY: 8 ok, 0 failed
- expected_RED_output: "SUMMARY: 0 ok, 1 failed（模块缺失）"
- actual_RED_output: "SUMMARY: 0 ok, 1 failed（develop 基线 phase_gate.py 缺失）"
- actual_output: "SUMMARY: 8 ok, 0 failed（四象限 + 两条边界全命中）"
- evidence_file: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261128T125145Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: develop 基线无 phase_gate.py，AT 直接失败；实现后四象限全部命中。
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-2
- id: AT-002
- requirement: 治理文档白名单与 governance-merge-gate 单源一致；Step 0b 已接入模块
- acceptance_target: 目标 4
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: t-phase-gate-01.sh 全绿 + pr-create-guarded Step 0b 引用 phase_gate.py
- evidence_level: unit
- artifact_ref: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261128T125145Z/verification/test-evidence/acceptance-2.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-phase-gate-01.sh
- expected_output: SUMMARY: 5 ok, 0 failed
- expected_RED_output: "SUMMARY: 1 ok, 4 failed"
- actual_RED_output: "SUMMARY: 1 ok, 4 failed（模块缺失、Step 0b 未接入、白名单不可解析）"
- actual_output: "SUMMARY: 5 ok, 0 failed"
- evidence_file: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261128T125145Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: 基线无模块、Step 0b 无接入；实现后白名单逐项一致。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

## Unit
- acceptance_target: 白名单单源 + 模块可执行
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 5 ok / 0 failed
- blocker_taxonomy: execution_pending_or_failed

## Integration
- acceptance_target: 四象限判据 + 全量 CI 0 failed
- testing_layer: integration
- target_environment: test-pre-merge-20261128T125145Z-dropped-closeout-pr
- required_evidence: AT-001 + bin/test-all --ci 0 failed
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
- acceptance_target: cluster-drop 工位文档经新通道成功合并
- testing_layer: end-to-end
- target_environment: develop merge chain
- required_evidence: pr-create/pr-merge receipts
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
- real_environment_status: pass
- real_environment_reason: `phase_gate.py` 在本工位（dropped 之外）实测；dropped docs-only 放行由 AT-001 Q1/Q6 覆盖，cluster-drop 工位随后用新通道实际提交。
