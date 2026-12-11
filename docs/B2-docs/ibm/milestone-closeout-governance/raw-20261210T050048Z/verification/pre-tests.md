# Pre-Tests: milestone 确定性收口 + detector 模型修复 + 门禁接线
- issue_id: I-20261210T050048Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: detector 从 I-* frontmatter 读取 phase_state，并按「有效队列成员」模型判定，兼容历史两种惯例
- acceptance_target: raw-20261210T050048Z 验收 1（frontmatter 真源 + 全量误报清零）
- testing_layer: unit
- target_environment: feature-local（fix-raw-20261210T050048Z-b1）
- required_evidence: `test-milestone-closeout-governance.py` 的 `test_frontmatter_phase_state` 与 `test_effective_queue_model` 通过
- evidence_level: mock
- artifact_ref: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/verification/test-evidence/at001-green.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-milestone-closeout-governance.py AT-001 && python3 docs/system/workspace/scripts/tests/unit/test-milestone-queue-alignment-01.py`
- expected_output: `[ok] AT-001 ...`，退出码 0
- expected_RED_output: frontmatter-only I-* 被报 missing phase_state；committed(status: completed)+completed_issues 并存被报队列不一致；退出码非 0
- actual_RED_output: 三项均 RED——AT-001 detector 模块不存在（rc=2）；AT-002 milestone-close 模块不存在（rc=2）；AT-003 gate 无 --milestone-queue-only（unrecognized arguments）。见 at00*-red.log
- actual_output: SUMMARY: 3 ok, 0 failed；AT-001/002/003 全部 [ok]，退出码 0。见 all-green.log
- evidence_file: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/verification/test-evidence/at001-green.log
- red-green-status: green
- status: pass
- blocker: execution_pending_or_failed
- red_how: 在 fixture 仓库写入 frontmatter-only 与 133 惯例两种 milestone/I-* 组合；改动前 detector 全报 FAIL（RED），改动后全绿（GREEN）

### acceptance-2
- id: AT-002
- requirement: `freely milestone-close <issue-id>` 校验通过后原子回写，校验失败 fail-closed
- acceptance_target: raw-20261210T050048Z 验收 2（确定性收口命令）
- testing_layer: integration
- target_environment: feature-local（fix-raw-20261210T050048Z-b1）
- required_evidence: `test-milestone-closeout-governance.py AT-002` 通过：good fixture 写回 status/completed_at/completed_issues；bad fixture（phase 未完成 / 平台未 closed）非零退出且文件不变
- evidence_level: integration
- artifact_ref: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/verification/test-evidence/at002-green.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-milestone-closeout-governance.py AT-002`
- expected_output: `[ok] AT-002 ...`，退出码 0
- expected_RED_output: 命令不存在（ModuleNotFoundError / 未识别子命令）→ 退出码非 0
- actual_RED_output: 三项均 RED——AT-001 detector 模块不存在（rc=2）；AT-002 milestone-close 模块不存在（rc=2）；AT-003 gate 无 --milestone-queue-only（unrecognized arguments）。见 at00*-red.log
- actual_output: SUMMARY: 3 ok, 0 failed；AT-001/002/003 全部 [ok]，退出码 0。见 all-green.log
- evidence_file: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/verification/test-evidence/at002-green.log
- red-green-status: green
- status: pass
- blocker: execution_pending_or_failed
- red_how: 命令未实现时 fixture 调用失败（RED）；实现后写回 + fail-closed 断言通过（GREEN）

### acceptance-3
- id: AT-003
- requirement: 门禁接线后故意制造漂移会被 governance-merge-gate 阻断；实例 M-20261209T080840Z-A 被正确收口
- acceptance_target: raw-20261210T050048Z 验收 3（强制门禁 + 本实例闭环）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T050048Z-b1
- required_evidence: `test-milestone-closeout-governance.py AT-003` 通过 + 真实仓库中 M-20261209T080840Z-A 出现 completed_at/completed_issues
- evidence_level: integration
- artifact_ref: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/verification/test-evidence/at003-green.log
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A5
- case_design: 在 fixture 上调用 `bin/governance-merge-gate`，注入 phase=completed 但仍在 committed_issues 的漂移，断言 exit != 0；在真实仓库执行 milestone-close 收口本实例
- test_command: `python3 docs/system/workspace/scripts/tests/test-milestone-closeout-governance.py AT-003`
- expected_output: `[ok] AT-003 ...`，退出码 0
- expected_RED_output: governance-merge-gate 不检查该维度，漂移被放行 → 退出码非 0
- actual_RED_output: 三项均 RED——AT-001 detector 模块不存在（rc=2）；AT-002 milestone-close 模块不存在（rc=2）；AT-003 gate 无 --milestone-queue-only（unrecognized arguments）。见 at00*-red.log
- actual_output: SUMMARY: 3 ok, 0 failed；AT-001/002/003 全部 [ok]，退出码 0。见 all-green.log
- evidence_file: docs/B2-docs/ibm/milestone-closeout-governance/raw-20261210T050048Z/verification/test-evidence/at003-green.log
- red-green-status: green
- status: pass
- blocker: execution_pending_or_failed
- red_how: 未接线时漂移 fixture 被 gate 放行（RED）；接线后阻断（GREEN）

## Unit
- acceptance_target: detector phase_state 读取与有效队列模型
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 构造 frontmatter-only completed I-* + 历史惯例组合
2. 断言 detector pass；构造漂移断言 detector fail

## Integration
- acceptance_target: milestone-close 写回与 fail-closed
- testing_layer: integration
- target_environment: feature worktree
- required_evidence: AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. good fixture 写回三字段
2. bad fixture 非零退出且文件字节不变

## End-to-End
- acceptance_target: 门禁阻断 + 真实实例收口
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: AT-003 通过 + 真实 milestones.md 实例收口
- blocker_taxonomy: execution_pending_or_failed
1. governance-merge-gate 漂移 fixture 阻断
2. 真实仓库执行收口并复核

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 在真实 worktree 执行 `freely milestone-close I-20261209T080840Z-A`，M-20261209T080840Z-A 的 committed 条目写入 status: completed + completed_at，且 completed_issues 出现在该 milestone 段内；`milestone_queue_alignment.py` 与 `governance-merge-gate --milestone-queue-only` 在真实仓库均 OK。
