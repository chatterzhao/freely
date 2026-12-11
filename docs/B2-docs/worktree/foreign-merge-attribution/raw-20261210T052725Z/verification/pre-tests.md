# Pre-Tests: wt-close foreign merge 归因
- issue_id: I-20261210T052725Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 同一 raw 的他人 merge 被归类为 superseded_by_foreign_merge 而非 post_merge_additions
- acceptance_target: raw 验收「并行重复工位可按 archive 路径收口」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 临时 repo 构造 foreign merge + 并行分支，运行 classify 断言 scenario/foreign_merge/has_merge
- target_environment: fix/raw-20261210T052725Z-b1
- required_evidence: OK_FOREIGN_MERGE_CLASSIFIED / OK_OWN_MERGE_NOT_FABRICATED
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/foreign-merge-attribution/raw-20261210T052725Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-postmerge-foreign-merge.py
- expected_output: OK_FOREIGN_MERGE_CLASSIFIED / OK_OWN_MERGE_NOT_FABRICATED
- expected_RED_output: AssertionError: scenario != superseded_by_foreign_merge
- actual_RED_output: AssertionError: scenario != superseded_by_foreign_merge
- actual_output: OK_FOREIGN_MERGE_CLASSIFIED / OK_OWN_MERGE_NOT_FABRICATED
- evidence_file: docs/B2-docs/worktree/foreign-merge-attribution/raw-20261210T052725Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线按 raw-key merge 数量判定；改用 second parent 祖先证明后归类正确。
## Unit
- acceptance_target: foreign 归类单命令验证
- testing_layer: unit
- target_environment: fix/raw-20261210T052725Z-b1
- required_evidence: AT-001 断言输出
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/unit/test-postmerge-foreign-merge.py` 两行 OK_* 全绿。
## Integration
- acceptance_target: wt-close prompt 给出 archive 路径
- testing_layer: integration
- target_environment: test-pre-merge-20261210T052725Z-b1
- required_evidence: AT-001 在 test-pre-merge 工位重跑的证据
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 dev green；merge 到 test-pre-merge 后重跑。
## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据绑定 HEAD
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 守卫具备正确归因。
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 临时 repo 确定性构造 foreign merge 场景，覆盖唯一改动面，无需外部 token。
