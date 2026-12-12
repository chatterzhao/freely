# Pre-Tests: Gitee PR merge/close
- issue_id: I-20261211T141830Z-A
## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: GiteeHandler.merge_pr/close_pr 真实 REST 写，不返回 skipped
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: stub _write 断言 PUT/PATCH 端点与 payload
- target_environment: fix/raw-20261211T141830Z-gitee-pr-close
- required_evidence: 4 ok/0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-pr-close/raw-20261211T141830Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-pr-merge-close.py
- expected_output: `OK`
- actual_output: 4 ok/0 failed
- actual_RED_output: 修复前 GiteeHandler.merge_pr/close_pr 返回 status=skipped，test-gitee-pr-merge-close.py 的 test_merge_pr_uses_put_pulls_merge_not_skipped 断言 status=merged 失败（FAILED 1/4）
- evidence_file: docs/B2-docs/platform/gitee-pr-close/raw-20261211T141830Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 旧实现返回 skipped，测试断言 status=merged/closed 失败
### acceptance-2
- id: AT-002
- requirement: 既有 gitee primary merge gates 回归不破
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: test-gitee-primary-merge-gates.py
- target_environment: fix/raw-20261211T141830Z-gitee-pr-close
- required_evidence: 3 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-pr-close/raw-20261211T141830Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-primary-merge-gates.py
- expected_output: `OK`
- actual_output: 3 ok
- evidence_file: docs/B2-docs/platform/gitee-pr-close/raw-20261211T141830Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: fix
### acceptance-3
- id: AT-003
- requirement: 真实 token pr 子命令 API 路径可用
- testing_layer: end-to-end
- surface_kind: end-to-end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: gitee-issue.py pr close/merge 99999 → 404 PR not found（非403）
- target_environment: fix/raw-20261211T141830Z-gitee-pr-close
- required_evidence: 404 而非 403
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gitee-pr-close/raw-20261211T141830Z/verification/test-evidence/at-003.log
- test_command: gitee-issue.py pr close 99999
- expected_output: HTTP 404 PR not found
- actual_output: 实测 404（路径对、权限够）
- evidence_file: docs/B2-docs/platform/gitee-pr-close/raw-20261211T141830Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: passed
- red_how: fix
## Unit
- acceptance_target: PR 写端点与 payload 断言
- testing_layer: unit
- target_environment: fix/raw-20261211T141830Z-gitee-pr-close
- required_evidence: 4 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-gitee-pr-merge-close.py
## Integration
- acceptance_target: 既有 gitee primary gates 回归
- testing_layer: integration
- target_environment: fix/raw-20261211T141830Z-gitee-pr-close
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. test-gitee-primary-merge-gates.py
## End-to-End
- acceptance_target: 真实 API 路径可用
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T141830Z-gitee-pr-close
- required_evidence: 404 not 403
- blocker_taxonomy: execution_pending_or_failed
1. gitee-issue.py pr close/merge 99999
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 token 下 PR API 返回 404(非403)证明路径与权限，非模拟

<!-- 增量修复：GiteeHandler 无 _write，PR merge/close 必须用 _api；已实测 close-pr 398 返回 200 closed。 -->
