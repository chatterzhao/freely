# Pre-Tests: wt-create 认领前先校验 develop 干净

- issue_id: I-20261210T130754Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: develop dirty 时 wt-create 在做工认领前退出，且无认领副作用
- acceptance_target: raw-20261210T130754Z 期望「先校验 develop 干净 / 可同步，再认领 doing」
- testing_layer: integration
- target_environment: test-pre-merge-20261210T130754Z-dirty-before-claim
- required_evidence: 进程级测试输出显示 dirty 仓库在 SENTINEL_CLAIM_REACHED 之前退出，且 stub python3 未被调用
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-1.log
- test_command: cd <project> && python3 docs/system/workspace/scripts/tests/test-wt-create-dirty-precheck.py > docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-1.log 2>&1
- expected_output: Ran 2 tests ... OK；包含 test_dirty_develop_exits_before_claim ... ok 与 test_clean_develop_allows_claim ... ok
- expected_RED_output: AssertionError: dirty pre-check marker not found in wt-create（测试无法提取预检块）
- actual_RED_output: AssertionError: dirty pre-check marker not found in wt-create；Ran 0 tests ... FAILED (errors=1)，证明当前 wt-create 缺少认领前的 dirty 预检（bug 可复现）
- actual_output: Ran 2 tests in 0.384s ... OK；test_clean_develop_allows_claim ok；test_dirty_develop_exits_before_claim ok
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A6
- case_design: 从真实 wt-create 提取预检块，在临时 git 仓库构造 dirty（unstaged+staged）与 clean 两种状态；stub claim 断言 dirty 时零调用、clean 时可达
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: fix——在干净 develop 上本应通过的测试因缺少预检标记而无法提取，直接复现「没有前置检查」这一 bug；两份测试同时覆盖 dirty 拦截与干净放行。

### acceptance-2
- id: AT-002
- requirement: 既有 doing 认领退出码契约不回归
- acceptance_target: test-wt-create-claim-exit 的三个断言（claimed rc3 / degraded rc1 / acquired rc0）
- testing_layer: integration
- target_environment: test-pre-merge-20261210T130754Z-dirty-before-claim
- required_evidence: 既有认领测试全部 PASSED
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-2.log
- test_command: cd <project> && python3 docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py > docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-2.log 2>&1
- expected_output: Ran 3 tests ... OK
- expected_RED_output: 修复引入预检后若破坏原认领块，则本测试失败
- actual_RED_output: 既有回归测试，RED 阶段不适用（其断言的认领退出码契约未被本修复改动）
- actual_output: Ran 3 tests in 0.212s ... OK；claimed rc3 / degraded rc1 / acquired rc0 三个断言全部通过
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 既有测试在修复前即 PASS（它验证的是未被改动的认领退出码契约），作为回归保护而非 RED 主判据。

### acceptance-3
- id: AT-003
- requirement: 变更通过跨平台门禁（shell 兼容、路径、UTF-8、锁/进程）
- acceptance_target: docs/CROSS_PLATFORM_CONTRACT.md CP-001~006
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: freely check-cross-platform 退出码 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-3.log
- test_command: cd <project> && freely check-cross-platform --project <project> > docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-3.log 2>&1
- expected_output: 退出码 0，无 CP-001~006 违规
- expected_RED_output: 若引入 bash 反模式或跨平台不兼容写法则报违规
- actual_RED_output: 静态门禁，RED 阶段尚无代码变更，不适用
- actual_output: [cross-platform-gate] ok: no known cross-platform anti-pattern found（退出码 0）
- evidence_file: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: pass
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 静态门禁，修复前因缺少变更而不适用；修复后在 dev/test 工位执行，确认未引入跨平台反模式。

## Unit

- acceptance_target: 预检块的 git diff 只读判定逻辑
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 中两份进程级测试（staged/unstaged、clean）覆盖
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-wt-create-dirty-precheck.py` — 验证预检块在临时 git 仓库中对 staged+unstaged dirty 与 clean 的判定（AT-001）。
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## Integration

- acceptance_target: 预检块在认领块之前的执行顺序与零副作用
- testing_layer: integration
- target_environment: test-pre-merge-20261210T130754Z-dirty-before-claim
- required_evidence: AT-001 + AT-002 证据
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely test-lane premerge-integration -- python3 docs/system/workspace/scripts/tests/test-wt-create-dirty-precheck.py` — 在 test-pre-merge 工位验证 dirty 时零认领、clean 时放行（AT-001）。
2. `./bin/freely test-lane premerge-integration -- python3 docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py` — 验证既有认领退出码契约不回归（AT-002）。

## End-to-End

- acceptance_target: 真实 freely wt-create 在 dirty develop 下不认领、干净 develop 下仍可创建工位
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T130754Z-dirty-before-claim → develop merge chain
- required_evidence: pr-create-guarded / pr-merge-guarded 门禁回执
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely check-cross-platform --project <project>` — 跨平台门禁（AT-003）。
2. `./bin/freely pr-create-guarded ...` → `./bin/freely pr-merge-guarded develop <branch>` — 受控 PR 与合并回执，验证 feature→test-pre-merge→develop 链路。

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 由 dogfood 运行 wt-create 创建本工位验证（真实平台认领发生且 develop 干净时流程正常）；dirty 分支由 AT-001 的临时仓库进程级测试覆盖，避免在真实平台制造悬挂认领。
