# Pre-Tests: pr-merge 无工位 fail-closed
- issue_id: I-20261211T082103Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 脚本含统一工位前置断言函数并在主流程无条件调用
- acceptance_target: FR-1
- testing_layer: unit
- surface_kind: static_source
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 静态读取 pr-merge-guarded，断言 `_freely_assert_merge_worktrees` 已定义且被调用，调用处无 `|| true`，且错误信息含恢复动作关键字
- target_environment: fix/raw-20261211T082103Z-merge-gate-no-worktree
- required_evidence: `SUMMARY: 4 ok, 0 failed`
- evidence_level: integration
- artifact_ref: docs/B2-docs/governance/pr-merge-gate/raw-20261211T082103Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-pr-merge-missing-worktree-fail-closed.py
- expected_output: `SUMMARY: 4 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 4 failed`
- actual_RED_output: `Ran 4 tests ... FAILED (failures=4)`
- actual_output: `Ran 5 tests ... OK`
- red-green-status: green
- status: passed
- red_how: fix — 基线无 helper 定义与主流程调用，4 条断言全 FAIL

### acceptance-2
- id: AT-002
- requirement: 工位缺失时断言函数返回非 0，且输出含可执行恢复动作
- acceptance_target: FR-1 / FR-2
- testing_layer: integration
- surface_kind: behavior
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 构造临时 git 仓库 + worktree list，source 分支含 raw-key 但无 dev/test 工位，调用断言函数并断言退出码非 0、stderr 含 `wt-create` 与 `test-gate`
- target_environment: test-pre-merge-20261211T082103Z-merge-gate-no-worktree
- required_evidence: 全部断言 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/governance/pr-merge-gate/raw-20261211T082103Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-pr-merge-missing-worktree-fail-closed.py
- expected_output: `[ok] missing worktree fails closed`
- expected_RED_output: `[FAIL] missing worktree fails closed` (函数不存在)
- actual_RED_output: `Ran 4 tests ... FAILED (failures=4)`
- actual_output: `Ran 5 tests ... OK`
- red-green-status: green
- status: passed
- red_how: fix — 基线脚本无 helper，行为断言 FAIL

### acceptance-3
- id: AT-003
- requirement: 既有 pr-merge fail-closed 测试无回归
- acceptance_target: FR-3
- testing_layer: integration
- surface_kind: regression
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 运行既有 `test-pr-merge-evidence-fail-closed.py`，断言全绿
- target_environment: fix/raw-20261211T082103Z-merge-gate-no-worktree
- required_evidence: OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/governance/pr-merge-gate/raw-20261211T082103Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-merge-evidence-fail-closed.py
- expected_output: OK
- expected_RED_output: OK
- actual_RED_output: OK
- actual_output: OK
- red-green-status: green
- status: passed
- red_how: regression — 基线即通过

## Unit
- acceptance_target: helper 行为与静态契约
- testing_layer: unit
- target_environment: fix/raw-20261211T082103Z-merge-gate-no-worktree
- required_evidence: 测试脚本全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-pr-merge-missing-worktree-fail-closed.py`。



## Integration
- acceptance_target: 工位缺失时 pr-merge 前置断言退出非 0 且给出恢复动作
- testing_layer: integration
- target_environment: test-pre-merge-20261211T082103Z-merge-gate-no-worktree
- required_evidence: acceptance-2.log 全部断言 ok
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-pr-merge-missing-worktree-fail-closed.py`，覆盖缺失与齐全两种工位状态。

## End-to-End
- acceptance_target: test-gate 记录 completed 证据，绑定当前 test 工位 HEAD
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261211T082103Z-merge-gate-no-worktree → develop merge chain
- required_evidence: guarded PR/merge 收据 + test-gate status=completed
- blocker_taxonomy: execution_pending_or_failed
1. 由 `freely test-gate run` 与 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 以真实 pr-merge-guarded 源码 + 真实 git worktree list 子进程验证 fail-closed 行为，覆盖工位缺失与齐全两条路径
1. 以 test 工位的执行日志与 test-gate 证据作证据。
