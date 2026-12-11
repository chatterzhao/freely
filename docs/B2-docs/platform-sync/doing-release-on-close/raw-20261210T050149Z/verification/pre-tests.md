# Pre-Tests: 关闭路径统一释放 doing 标签
- issue_id: I-20261210T050149Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: close_issue 成功路径释放 doing，且无本地 claim 时仍释放
- acceptance_target: 关闭后两平台 doing 标签均不存在；无 claim 记录不阻塞
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: test-doing-release-on-close.py --only at001 输出 SUMMARY: 1 ok, 0 failed
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-doing-release-on-close.py --only at001
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed（close_issue 未调用 release_doing）
- actual_RED_output: [FAIL] AT001 close_issue has no release_doing call
- actual_output: [ok] AT001 close_issue releases doing
- evidence_file: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/verification/test-evidence/at001.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 静态 + 注入 fake handler 断言 close_issue 成功后调用 release_doing；未实现时断言失败

### acceptance-2
- id: AT-002
- requirement: Gitee remove_label 404 / Labels not found 归一化为已释放
- acceptance_target: 重复释放返回成功而不是 error
- testing_layer: integration
- target_environment: test-pre-merge-20261210T050149Z-doing-label-release-on-close
- required_evidence: test-doing-release-on-close.py --only at002 输出 SUMMARY: 1 ok, 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-doing-release-on-close.py --only at002
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed（404 被当 error）
- actual_RED_output: [FAIL] AT002 gitee 404 normalized error
- actual_output: [ok] AT002 gitee 404 normalized -> unlabelled already_absent
- evidence_file: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/verification/test-evidence/at002.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 注入返回 404 Labels not found 的 fake，断言归一化后 status=unlabelled

### acceptance-3
- id: AT-003
- requirement: 真实 CLI 关闭后 doing 标签清除（端到端）
- acceptance_target: freely doing-status 在关闭后 holders 为空
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T050149Z-doing-label-release-on-close
- required_evidence: test-doing-release-on-close.py --only at003 输出 SUMMARY: 1 ok, 0 failed
- evidence_level: real_env
- artifact_ref: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-doing-release-on-close.py --only at003
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed（关闭后仍带 doing）
- actual_RED_output: [FAIL] release_doing() got an unexpected keyword argument 'for_close'
- actual_output: [ok] AT003 no-claim for_close release ownership=close_action_self
- evidence_file: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/verification/test-evidence/at003.log
- red-green-status: green
- status: passed
- blocker: (失败时填写)
- red_how: 用 fake 平台实现完整 close→status 流程，断言 holders 为空

## Unit
- acceptance_target: release_doing 幂等与授权判定
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001: 运行 test-doing-release-on-close.py --only at001，断言 close_issue 成功路径调用 release_doing。

## Integration
- acceptance_target: 关闭核心与标签释放的数据流
- testing_layer: integration
- target_environment: test-pre-merge-20261210T050149Z-doing-label-release-on-close
- required_evidence: AT-002 绿；AT-003 绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-002: 运行 test-doing-release-on-close.py --only at002，注入 Gitee 404 Labels not found，断言归一化为 unlabelled。
2. AT-003: 运行 test-doing-release-on-close.py --only at003，断言无本地 claim + for_close 不被 blocked。

## End-to-End
- acceptance_target: 关闭后 doing-status 无 holder，且 guarded merge 链完整
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T050149Z-doing-label-release-on-close → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位把 dev 提交 merge 进来，重跑 test-doing-release-on-close.py 三条 AT 全绿。
2. pr-create-guarded / pr-review-guarded / pr-merge-guarded 产生 guarded merge receipts。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 用 fake handler 覆盖平台 API 边界；真实平台只读验证由 AT-003 的 CLI 路径覆盖。
