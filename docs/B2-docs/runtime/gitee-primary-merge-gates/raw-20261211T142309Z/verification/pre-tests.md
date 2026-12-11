# Pre-Tests: 合并门禁平台角色中立化

- issue_id: I-20261211T142309Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: pr-merge-guarded Local↔Remote sync 使用 platform-roles primary remote
- acceptance_target: gitee 配置下 source 只推 gitee 不被误判为未推送
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 源码断言 sync 段引用 $_PM_PRIMARY_REMOTE 且不含硬编码 github
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-primary-merge-gates.py
- expected_output: Ran 3 tests ... OK
- expected_RED_output: AssertionError: sync check must resolve the primary code remote
- actual_RED_output: AssertionError: '$_PM_PRIMARY_REMOTE' not found in sync block
- actual_output: Ran 3 tests ... OK
- evidence_file: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: A1-A3
- case_design: 读取 pr-merge-guarded 的 Local↔Remote sync 段，断言引用 primary remote 变量
- blocker:
- red_how: fix——改前段内硬编码 github，断言失败，复现「只推 gitee 被误判」

### acceptance-2
- id: AT-002
- requirement: raw closeout PR 检查平台中立（gitee open PR 可见）
- acceptance_target: closeout gate 不再只查 github
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 源码断言 _platform_pr_open 调用 pr_open_check，且行为断言 found=True 时返回 True
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-primary-merge-gates.py
- expected_output: Ran 3 tests ... OK
- expected_RED_output: AssertionError: closeout gate must use the platform-neutral PR check
- actual_RED_output: AssertionError: 'pr_open_check' not found in _open_pr_to_develop block
- actual_output: Ran 3 tests ... OK
- evidence_file: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: A1,A4
- case_design: 源码断言 + monkeypatch _platform_pr_open 返回 True 的行为断言
- blocker:
- red_how: fix——改前只跑 gh pr list，断言失败

### acceptance-3
- id: AT-003
- requirement: 既有 closeout/deadlock 测试不回归，语法检查通过
- acceptance_target: test-closeout-deadlock.py 5 tests OK；py_compile/bash -n OK
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 进程输出 5 tests OK 与 syntax OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/test-closeout-deadlock.py
- expected_output: Ran 5 tests ... OK
- expected_RED_output: 静态回归，RED 阶段无代码变更不适用
- actual_RED_output: 静态回归，RED 阶段无代码变更不适用
- actual_output: Ran 5 tests ... OK；py_compile OK；bash -n OK
- evidence_file: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: pass
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A6
- case_design: 运行既有 closeout-deadlock 回归测试与语法检查
- blocker:
- red_how: 静态回归，改前无代码变更不适用


## Unit
- acceptance_target: 两处平台硬编码改动的源码断言 + closeout 行为断言
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 / AT-002 三断言 GREEN
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-gitee-primary-merge-gates.py`（AT-001/AT-002：3 tests OK）
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## Integration
- acceptance_target: 既有 closeout/deadlock 回归 + 语法检查 + 跨平台门禁
- testing_layer: integration
- target_environment: test-pre-merge-20261211T142309Z-gitee-primary-merge-gates
- required_evidence: AT-003 证据（5 tests OK；py_compile/bash -n OK）
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-closeout-deadlock.py`（AT-003：5 tests OK）
2. `python3 -m py_compile docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py` && `bash -n docs/system/workspace/scripts/worktree/pr-merge-guarded`（AT-003）
3. `./bin/freely check-cross-platform --project <project>`（跨平台门禁）

## End-to-End
- acceptance_target: 受控 PR 与合并门禁回执（gitee-primary 配置下不再撞 github 硬编码）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261211T142309Z-gitee-primary-merge-gates → develop merge chain
- required_evidence: pr-create-guarded / pr-merge-guarded 门禁回执
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely pr-create-guarded ...` → `./bin/freely pr-merge-guarded develop fix/raw-20261211T142309Z-gitee-primary-merge-gates`

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 修复由 dogfood 在 gitee-primary + github-intake 真实配置下触发并完成一次受控合并验证；测试工位隔离验证，不污染主目录
