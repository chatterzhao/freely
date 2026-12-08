# Pre-Tests: 批次③迁移
- issue_id: I-20261128T123615Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 4 命令迁移完成且 projection 一致
- acceptance_target: bin/ 均为 delegate，scripts/ 承载实现
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 脚本静态检查
- required_evidence: 1 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/implementation-in-bin/raw-20261128T123615Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-batch3-migration.py
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed
- actual_RED_output: SUMMARY: 0 ok, 1 failed（基线命令仍在 bin/）
- actual_output: SUMMARY: 1 ok, 0 failed
- evidence_file: docs/B2-docs/worktree-lifecycle/implementation-in-bin/raw-20261128T123615Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 4 个 scripts/ 文件存在、bin/ 为 exec wrapper、check-bin-projection 通过
- red_how: fix — 基线未迁移，必 RED。

## Unit
- acceptance_target: 迁移契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-batch3-migration-01.sh

## Integration
- acceptance_target: projection 一致
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-batch3-migration.py

## End-to-End
- acceptance_target: 命令仍可用
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: wrapper 正确
- blocker_taxonomy: execution_pending_or_failed
1. bash -n bin/freely-review

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
