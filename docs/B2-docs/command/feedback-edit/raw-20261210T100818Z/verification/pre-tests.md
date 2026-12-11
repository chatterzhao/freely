# Pre-Tests: feedback edit 临时文件与谎报修复
- issue_id: I-20261210T100818Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: discovery stub 路径不谎报本地写回，输出 platform-only 提示
- acceptance_target: raw 验收「无本地文档路径不再谎报」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 从真实 runtime/freely 源码提取 edit 分支，断言 stub 提示存在且本地写回受 _tmp_issue 门控
- target_environment: fix/raw-20261210T100818Z-feedback-edit-temp-leak
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-edit-temp-lifecycle.py
- expected_output: `SUMMARY: 8 ok, 0 failed`
- expected_RED_output: `SUMMARY: 2 ok, 6 failed`
- actual_RED_output: `SUMMARY: 2 ok, 6 failed`
- actual_output: `SUMMARY: 8 ok, 0 failed`
- evidence_file: docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线源码无 _tmp_issue 标志与 platform-only 提示

### acceptance-2
- id: AT-002
- requirement: discovery stub 在成功/失败路径均清理，真实本地文档路径回归保留
- acceptance_target: raw 验收「成功路径不清理临时文件」+「AT-001 第 4 条断言缺失」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 从真实源码取出 cleanup 行，在真实临时文件上执行，验证文件被删除；回归断言真实路径提示仍在
- target_environment: test-pre-merge-20261210T100818Z-feedback-edit-temp-leak
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-edit-temp-lifecycle.py
- expected_output: `[ok] cleanup 行在真实文件上生效`、`[ok] 真实本地文档路径回归保留`
- expected_RED_output: `[FAIL] cleanup 行在真实文件上生效`
- actual_RED_output: `[FAIL] cleanup 行在真实文件上生效`
- actual_output: 两项均 `[ok]`
- evidence_file: docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线无清理行，临时文件残留

## Unit
- acceptance_target: edit 分支静态/行为断言
- testing_layer: unit
- target_environment: fix/raw-20261210T100818Z-feedback-edit-temp-leak
- required_evidence: 8 ok, 0 failed
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-feedback-edit-temp-lifecycle.py`。

## Integration
- acceptance_target: 既有 discovery 契约无回归
- testing_layer: integration
- target_environment: test-pre-merge-20261210T100818Z-feedback-edit-temp-leak
- required_evidence: 8 ok, 0 failed
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-feedback-edit-platform-discovery.py`。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T100818Z-feedback-edit-temp-leak → develop merge chain
- required_evidence: guarded PR/merge 收据
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 命令输出与临时文件语义以真实源码驱动测试 + 真实临时文件行为验证
1. 以 test 工位的 EVIDENCE_SHA256 作证据。
