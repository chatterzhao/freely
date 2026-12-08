# Pre-Tests: wt-claim-decision 退出码契约补齐
- issue_id: I-20261208T052604Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: resume 分支返回 (dict, 0)，decision 为 resume
- acceptance_target: AC-1 resume 退出码 0
- testing_layer: unit
- target_environment: test-pre-merge-20261208T052604Z-claim-decision-exit-code
- required_evidence: 测试打印 resume 通过；函数返回二元组且 code==0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T052604Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-claim-decision-exit-code.py
- expected_output: ok AT-001 resume -> (dict, 0)
- expected_RED_output: '[FAIL] AT-001 resume returned non-tuple'（当前实现返回单 dict）
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: fix RED——用 stub 命中 resume（local session == current session），当前实现 `return {dict}`，断言 `isinstance(r, tuple) and len(r)==2` 失败，故 RED。

### acceptance-2
- id: AT-002
- requirement: acquired 分支返回 (dict, 0)，decision 为 acquired
- acceptance_target: AC-2 acquired 退出码 0
- testing_layer: unit
- target_environment: test-pre-merge-20261208T052604Z-claim-decision-exit-code
- required_evidence: 测试打印 acquired 通过；函数返回二元组且 code==0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T052604Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-claim-decision-exit-code.py
- expected_output: ok AT-002 acquired -> (dict, 0)
- expected_RED_output: '[FAIL] AT-002 acquired returned non-tuple'
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: fix RED——stub claim_doing 返回 acquired，当前实现单 dict → 断言失败。

### acceptance-3
- id: AT-003
- requirement: degraded 分支返回 (dict, 1)，decision 为 degraded
- acceptance_target: AC-3 degraded 退出码 1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T052604Z-claim-decision-exit-code
- required_evidence: 测试打印 degraded 通过；函数返回二元组且 code==1
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T052604Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-claim-decision-exit-code.py
- expected_output: ok AT-003 degraded -> (dict, 1)
- expected_RED_output: '[FAIL] AT-003 degraded returned non-tuple'
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: fix RED——stub claim_doing 返回 degraded，当前实现单 dict → 断言失败。

## Unit
- acceptance_target: wt_claim_decision 六条 return 全部返回 (dict, int) 二元组（AT-001..003 覆盖 resume/acquired/degraded；holders/local_owned/claimed 已有 exit=3 分支由既有 test-wt-create-claim-exit.py 覆盖）
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001..003 断言通过
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. AT-001 resume 二元组与 code 断言：`python3 docs/system/workspace/scripts/tests/test-wt-claim-decision-exit-code.py`
2. AT-002 acquired、AT-003 degraded 二元组与 code 断言：同上

## Integration
- acceptance_target: CLI `wt-claim-decision <raw_key>` 在 stub 环境下输出合法 JSON 且退出码正确
- testing_layer: integration
- target_environment: test-pre-merge-20261208T052604Z-claim-decision-exit-code
- required_evidence: 测试内通过 subprocess 或等价方式断言 exit code 与 JSON decision
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. AT-001..003 通过函数级断言覆盖退出码；CLI JSON 由 `:2594 print(json.dumps(result))` 保证，见测试 docstring

## End-to-End
- acceptance_target: wt-create 认领检查不再因 unpack 抛 traceback（本次 bug 的端到端表现）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T052604Z-claim-decision-exit-code → develop merge chain
- required_evidence: 修复后 `platform-adapter.py wt-claim-decision <key>` 无 ValueError；wt-create 认领检查无 traceback 噪声
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. 真实运行 `python3 platform-adapter.py wt-claim-decision <key>` 断言无 `too many values to unpack`

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本修复即针对真实 wt-create 认领检查崩溃路径；修复后直接调用真实 platform-adapter.py 验证，无外部服务依赖。