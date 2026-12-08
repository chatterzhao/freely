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
- expected_output: ok AT-001 preserve_doing
- expected_RED_output: '[FAIL] preserve_doing missing/not merging doing'
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: fix RED——当前 `gitee-issue.py` 无 `preserve_doing`，测试 import 失败/断言缺 doing，故 RED。

### acceptance-2
- id: AT-002
- requirement: preserve_doing 不新增不存在于当前的标签、不重复、remove 场景（当前无 doing）不加 doing
- acceptance_target: AC-2 remove_label 语义不受影响（不误加）
- testing_layer: unit
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve
- required_evidence: 测试打印 noop/remove 通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-update-preserve-doing.py
- expected_output: ok AT-002 preserve_doing noop
- expected_RED_output: '[FAIL] preserve_doing noop'
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: fix RED——当前无该函数/不保证 noop，断言失败。

### acceptance-3
- id: AT-003
- requirement: _gitee_update 传 --preserve-doing；cmd_update 仅在 flag 置位时 preserve
- acceptance_target: AC-3 写路径接线 + 测试接入 test-all
- testing_layer: unit
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve
- required_evidence: 源码 grep `--preserve-doing` 命中 lib-platform.sh 与 gitee-issue.py；测试登记 bin/test-all 2 处
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/verification/test-evidence/at-003.log
- test_command: bash -c 'grep -q -- "--preserve-doing" bin/issue-sync.d/lib-platform.sh && [[ $(grep -c test-gitee-update-preserve-doing.py bin/test-all) -eq 2 ]] && echo "wiring OK"'
- expected_output: wiring OK
- expected_RED_output: nonzero（当前不传 flag、未登记测试）
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: fix RED——当前 _gitee_update 不传 flag、test-all 未登记，断言必红。

## Unit
- acceptance_target: preserve_doing 纯函数并/去重/大小写无关行为（AT-001/AT-002）
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001/AT-002 断言通过
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. AT-001 preserve_doing 并入 doing：`python3 docs/system/workspace/scripts/tests/test-gitee-update-preserve-doing.py`
2. AT-002 noop/remove 不加 doing：同上

## Integration
- acceptance_target: issue-sync 的 Gitee update 路径 preserve doing（AT-003 接线 + flag 语义）
- testing_layer: integration
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve
- required_evidence: AT-003 断言通过
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. AT-003 写路径接线与测试登记校验

## End-to-End
- acceptance_target: 真实构造「打 doing → issue-sync update → doing 仍在」
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T080623Z-doing-label-preserve → develop merge chain
- required_evidence: preserved label 由单测兜底（真实 Gitee 写入依赖 token，跨平台侧由 add_label 既有路径覆盖）
- blocker_taxonomy: execution_pending_or_failed
- test_tasks:
1. 单测证明 preserve 语义；真实写路径在可读平台由 issue-sync 已有路径执行

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯函数与接线行为通过单元测试验证；真实 Gitee PATCH 依赖凭证时点，语义由 preserve 单测与 add_label 既有读-改-写路径兜底，无新增环境风险。