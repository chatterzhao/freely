# Pre-Tests: gitee close guidance
- issue_id: I-20261212T054514Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: close 失败保留原始 HTTP 错误 + 全状态排查引导；成功路径不变
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: test-gitee-close-guidance.py（11 断言）+ 真实 close IL28LJ 端到端
- target_environment: fix/raw-20261212T054514Z-gitee-close-guidance
- required_evidence: 11 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-close-guidance/raw-20261212T054514Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-close-guidance.py
- expected_output: OK
- actual_output: 11 ok/0 failed
- actual_RED_output: 修复前 GiteeHandler.close_issue 失败仅返回 status=error（丢弃 r.stderr），issue-sync 展示空错误 `IL28LJ: `，无法区分不存在/已关闭。
- evidence_file: docs/B2-docs/platform/gitee-close-guidance/raw-20261212T054514Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix
### acceptance-2
- id: AT-002
- requirement: lifecycle 打印 guidance
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: _report_platform_statuses 渲染 guidance 行
- target_environment: fix/raw-20261212T054514Z-gitee-close-guidance
- required_evidence: guidance 出现在 stderr
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-close-guidance/raw-20261212T054514Z/verification/test-evidence/at-002.log
- test_command: test-gitee-close-guidance.py::lifecycle renders guidance
- expected_output: OK
- actual_output: ok
- evidence_file: docs/B2-docs/platform/gitee-close-guidance/raw-20261212T054514Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: guidance 内容 + close 结果
- testing_layer: unit
- target_environment: fix/raw-20261212T054514Z-gitee-close-guidance
- required_evidence: 11 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-gitee-close-guidance.py
## Integration
- acceptance_target: lifecycle 渲染
- testing_layer: integration
- target_environment: fix/raw-20261212T054514Z-gitee-close-guidance
- required_evidence: ok
- blocker_taxonomy: execution_pending_or_failed
1. _report_platform_statuses
## End-to-End
- acceptance_target: 真实 gitee close 404 + 引导
- testing_layer: end-to-end
- target_environment: fix/raw-20261212T054514Z-gitee-close-guidance
- required_evidence: HTTP 404 + list --state ''
- blocker_taxonomy: execution_pending_or_failed
1. close IL28LJ via adapter
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 gitee API close 不存在 issue，端到端拿到 HTTP 404 + 引导命令
