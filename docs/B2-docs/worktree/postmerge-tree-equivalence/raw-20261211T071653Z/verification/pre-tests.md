# Pre-Tests: tree-equivalence fallback
- issue_id: I-20261211T071653Z-A
- owner_issue: docs/B2-docs/worktree/postmerge-tree-equivalence/raw-20261211T071653Z/issues/I-20261211T071653Z-A.md

## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: tree 相同的 merge 提交被判等价且允许丢弃
- acceptance_target: 临时仓库中 develop merge 回 fix，diff 空，classify allow_discard=True
- testing_layer: integration
- target_environment: fix-raw-20261211T071653Z-harness-capability-alignment
- required_evidence: tree_equivalent=True、target_tree==branch_tree、commits 等价
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/postmerge-tree-equivalence/raw-20261211T071653Z/verification/test-evidence/at-001.log
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- case_design: 临时 git 仓库复现跨设备残留 merge 提交，调用 classify() 断言。
- test_command: python3 docs/system/workspace/scripts/tests/test-postmerge-tree-equivalence.py PostmergeTreeEquivalenceTest.test_01_tree_identical_merge_is_discardable
- expected_output: ok
- expected_RED_output: 修复前 merge 提交 NOT-EQUIV 且 allow_discard=False
- actual_output: ok
- evidence_file: docs/B2-docs/worktree/postmerge-tree-equivalence/raw-20261211T071653Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass

### acceptance-2
- id: AT-002
- requirement: 真实 tree 差异仍阻断丢弃
- acceptance_target: 唯一内容提交存在时 tree_equivalent=False 且 allow_discard=False
- testing_layer: integration
- target_environment: fix-raw-20261211T071653Z-harness-capability-alignment
- required_evidence: 负例断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/postmerge-tree-equivalence/raw-20261211T071653Z/verification/test-evidence/at-002.log
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- case_design: 临时仓库追加唯一内容提交，断言仍阻断。
- test_command: python3 docs/system/workspace/scripts/tests/test-postmerge-tree-equivalence.py PostmergeTreeEquivalenceTest.test_02_unique_content_is_not_discardable
- expected_output: ok
- expected_RED_output: 不适用
- actual_output: ok
- evidence_file: docs/B2-docs/worktree/postmerge-tree-equivalence/raw-20261211T071653Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass

## Unit
- acceptance_target: 两个判据
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 2/2 OK
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. python3 docs/system/workspace/scripts/tests/test-postmerge-tree-equivalence.py → OK。

## Integration
- acceptance_target: wt-close 消费 classify 结果
- testing_layer: integration
- target_environment: feature-local
- required_evidence: JSON 含 tree_equivalent 字段
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. classify() 输出新增字段。

## End-to-End
- acceptance_target: test-pre-merge → develop merge chain
- testing_layer: end-to-end
- target_environment: test-pre-merge
- required_evidence: test-gate run rc=0
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. freely test-gate run → rc=0。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 worktree 2/2 OK；临时仓库复现实证。
