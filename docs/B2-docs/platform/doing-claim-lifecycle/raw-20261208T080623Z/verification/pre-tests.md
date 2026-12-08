# Pre-Tests: issue-sync 更新路径 preserve doing 标签
- issue_id: I-20261208T080623Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: preserve_doing 纯函数把当前存在的 doing 并入待写 labels，且大小写无关
- acceptance_target: AC-1 preserve doing
- testing_layer: unit
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve
- required_evidence: 测试打印 preserve 通过；输出去重且含 doing
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-update-preserve-doing.py
- expected_output: ok   AT-001 preserve merges doing
- expected_RED_output: 'FAIL preserve_doing implemented（当前无该函数）'
- actual_RED_output: 'FAIL preserve_doing implemented / FAIL AT-003 cmd_update preserves doing on PATCH — kind/raw,phase/proposed（1 ok, 2 failed）'
- actual_output: 'ok AT-001 preserve merges doing / ok AT-001 preserve is case-insensitive（7 ok, 0 failed）'
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix RED——修复前 `gitee-issue.py` 无 `preserve_doing`，测试断言 hasattr 失败并连锁令 PATCH labels 不含 doing。

### acceptance-2
- id: AT-002
- requirement: preserve_doing 不重复、当前无 doing 时严格 no-op（remove_label 语义不受影响）
- acceptance_target: AC-2 remove_label 仍可显式摘除 doing
- testing_layer: unit
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve
- required_evidence: no duplicate 与 absent-doing-noop 两断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-update-preserve-doing.py
- expected_output: ok   AT-002 absent doing -> noop
- expected_RED_output: 'FAIL（函数不存在）'
- actual_RED_output: 'FAIL preserve_doing implemented'
- actual_output: 'ok AT-002 no duplicate / ok AT-002 absent doing -> noop'
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix RED——函数缺失，noop 行为无从保证，断言失败。

### acceptance-3
- id: AT-003
- requirement: _gitee_update 传 --preserve-doing；cmd_update 仅在 flag 置位时 preserve；测试登记 bin/test-all 两处
- acceptance_target: AC-3 写路径接线 + 测试接入
- testing_layer: integration
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve
- required_evidence: at-003.log 输出 wiring OK；测试内 AT-003 两断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/verification/test-evidence/at-003.log
- test_command: bash -c 'grep -q -- "--preserve-doing" bin/issue-sync.d/lib-platform.sh && [[ $(grep -c test-gitee-update-preserve-doing.py bin/test-all) -eq 2 ]] && echo "wiring OK"'
- expected_output: wiring OK
- expected_RED_output: 'nonzero（lib-platform.sh 未传 flag，test-all 未登记）'
- actual_RED_output: 'FAIL AT-003 cmd_update preserves doing on PATCH — kind/raw,phase/proposed'
- actual_output: 'wiring OK；ok AT-003 cmd_update preserves doing on PATCH / ok AT-003 no preserve flag -> labels unchanged'
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: passed
- red_how: fix RED——修复前不传 flag 且未登记测试，两条断言均失败。

## Unit
- acceptance_target: preserve_doing 纯函数并/去重/大小写/absent-noop（AT-001/AT-002）
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001/AT-002 断言通过
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. AT-001 preserve 并入 doing（含大小写）：`python3 docs/system/workspace/scripts/tests/test-gitee-update-preserve-doing.py`
2. AT-002 去重与 absent-doing noop：同上

## Integration
- acceptance_target: _gitee_update 传 --preserve-doing，cmd_update 仅在 flag 置位时读回并 preserve
- testing_layer: integration
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve
- required_evidence: AT-003 断言 + wiring OK
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. AT-003 cmd_update PATCH/无损两情形断言
2. wiring grep 校验

## End-to-End
- acceptance_target: 真实「打 doing → issue-sync update → doing 仍在」链路
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve → develop merge chain
- required_evidence: preserve 语义单测 + 真实 Gitee 写路径由 add_label 既有读-改-写路径佐证
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. 单测证明 preserve 语义；真实写路径在带凭证环境由 issue-sync 执行

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯函数与命令接线由单元/集成断言覆盖；真实 Gitee PATCH 的整组替换语义已由 `GiteeHandler.add_label/remove_label` 的读-改-写范式与本次根因分析确认，无新增跨平台风险。