# Pre-Tests: pr-create-guarded 参数接口统一

- issue_id: I-20261210T135849Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 按帮助传 --title/--body/--base（含等号形式）时参数正确解析，--body 不再被当成位置参数
- acceptance_target: raw-20261210T135849Z 期望「帮助与实现统一，真正解析 flags」
- testing_layer: integration
- target_environment: test-pre-merge-20261210T135849Z-pr-create-flags
- required_evidence: 进程级测试输出显示 flag 调用解析为期望值，统一解析标记存在
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-1.log
- test_command: cd <project> && python3 docs/system/workspace/scripts/tests/test-pr-create-flags.py > docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-1.log 2>&1
- expected_output: Ran N tests ... OK；包含 flag 解析、等号形式、位置回退、默认值全部 ok
- expected_RED_output: AssertionError: unified argument parsing marker not found in pr-create-guarded
- actual_RED_output: AssertionError: unified argument parsing marker not found in pr-create-guarded；Ran 0 tests ... FAILED (errors=1)，证明当前实现未解析 flags（bug 可复现）
- actual_output: Ran 5 tests ... OK；test_flag_call_parses_each_value / test_equals_form / test_positional_fallback_backward_compatible / test_defaults_when_no_args / test_flags_win_over_positional 全部 ok
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A6
- case_design: 从真实 pr-create-guarded 提取带固定标记的解析块，在受控 bash 中以 flag/等号/位置/无参四种调用注入，断言 title/body/base 解析值
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: fix——在改前脚本上测试无法提取到统一解析标记，直接复现「实现未解析 flags」这一 bug。

### acceptance-2
- id: AT-002
- requirement: 变更通过跨平台门禁（shell 兼容、路径、UTF-8、锁/进程）
- acceptance_target: docs/CROSS_PLATFORM_CONTRACT.md CP-001~006
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: freely check-cross-platform 退出码 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-2.log
- test_command: cd <project> && freely check-cross-platform --project <project> > docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-2.log 2>&1
- expected_output: 退出码 0，无 CP-001~006 违规
- expected_RED_output: 若引入 bash 反模式或跨平台不兼容写法则报违规
- actual_RED_output: 静态门禁，RED 阶段尚无代码变更，不适用
- actual_output: [cross-platform-gate] ok: no known cross-platform anti-pattern found（退出码 0）
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 静态门禁，修复前因缺少变更而不适用；修复后在 dev/test 工位执行，确认未引入跨平台反模式。

### acceptance-3
- id: AT-003
- requirement: 位置参数回退与默认值保持不变，向后兼容既有调用
- acceptance_target: raw-20261210T135849Z 期望「保留向后兼容」
- testing_layer: integration
- target_environment: test-pre-merge-20261210T135849Z-pr-create-flags
- required_evidence: AT-001 中位置参数回退与无参默认值两份断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-3.log
- test_command: cd <project> && python3 docs/system/workspace/scripts/tests/test-pr-create-flags.py > docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-3.log 2>&1
- expected_output: test_positional_fallback ... ok；test_default_base ... ok
- expected_RED_output: 修复引入解析后若破坏位置回退或默认值，则本测试失败
- actual_RED_output: 与 AT-001 同一测试文件；RED 阶段因缺标记整体失败，作为回归保护而非独立 RED 判据
- actual_output: Ran 4 tests ... OK；位置参数回退与默认值断言均通过（AT-003）
- evidence_file: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: pass
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 与 AT-001 同源，验证 flag 解析不破坏旧调用；旧行为在修复前即成立，作为回归保护。

## Unit

- acceptance_target: 解析块的 flag/等号/位置/默认值分支判定
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 / AT-003 进程级测试覆盖四种调用形态
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-pr-create-flags.py` — 验证解析块对 flag、等号、位置回退、默认值的处理（AT-001/AT-003）。
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## Integration

- acceptance_target: 解析块在真实脚本中的存在性与不破坏下游参数传递
- testing_layer: integration
- target_environment: test-pre-merge-20261210T135849Z-pr-create-flags
- required_evidence: AT-001 + AT-003 证据；grep 确认 :560 guarded-pr-update 调用未改
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely test-lane premerge-integration -- python3 docs/system/workspace/scripts/tests/test-pr-create-flags.py` — 在 test-pre-merge 工位验证四种调用形态（AT-001/AT-003）。
2. `grep -n 'guarded-pr-update' docs/system/workspace/scripts/worktree/pr-create-guarded` — 确认下游消费者签名未变（AT-003）。

## End-to-End

- acceptance_target: 真实 freely pr-create-guarded 在按帮助传 flag 时不再因参数错位失败
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T135849Z-pr-create-flags → develop merge chain
- required_evidence: pr-create-guarded / pr-merge-guarded 门禁回执
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely check-cross-platform --project <project>` — 跨平台门禁（AT-002）。
2. `./bin/freely pr-create-guarded --title 'T' --body 'B' --base develop` → `./bin/freely pr-merge-guarded develop <branch>` — 受控 PR 与合并回执，验证 flag 接口在真实流程可用。

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 由本轮 wt-create 创建工位并在 test-pre-merge 工位以 flag 接口真实执行 pr-create-guarded（按帮助调用不再报 argument --base: expected one argument）；下游 PR 流程用 flag 形式验证。
