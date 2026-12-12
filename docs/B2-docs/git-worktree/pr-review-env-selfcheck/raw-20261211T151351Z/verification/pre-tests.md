# Pre-Tests: I-20261211T151351Z-A
- issue_id: I-20261211T151351Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: review 环境自检三项（分支存在、工位非 ROOT_DIR、diff 非空）缺失即阻断
- acceptance_target: raw 期望：无工位/无分支不静默降级
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 静态解析 pr-review-guarded 含 show-ref 守卫、ROOT_DIR 回退守卫、空 diff 守卫；bash -n 通过
- target_environment: fix/raw-20261211T151351Z-pr-review-env-selfcheck
- required_evidence: 三行 OK + bash -n
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/pr-review-env-selfcheck/raw-20261211T151351Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-pr-review-env-selfcheck.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: FAIL branch existence guard
- actual_RED_output: FAIL branch existence guard
- evidence_file: docs/B2-docs/git-worktree/pr-review-env-selfcheck/raw-20261211T151351Z/verification/test-evidence/acceptance-1.log
- actual_output: SUMMARY: 3 ok, 0 failed
- red-green-status: green
- status: passed
- red_how: fix — 入口加 show-ref 与 ROOT_DIR 回退守卫；diff 空即阻断。

## Unit
- acceptance_target: 守卫结构断言
- testing_layer: unit
- target_environment: fix/raw-20261211T151351Z-pr-review-env-selfcheck
- required_evidence: AT-001 三行 OK + bash -n
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-pr-review-env-selfcheck.py 三行 OK；bash -n 通过。

## Integration
- acceptance_target: 换设备 review 实测
- testing_layer: integration
- target_environment: test-pre-merge-20261211T151351Z-pr-review-env-selfcheck
- required_evidence: test 工位重跑 AT-001 green
- blocker_taxonomy: execution_pending_or_failed
1. test 工位重跑 AT-001 green。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含守卫。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 守卫为纯本地校验结构断言，不依赖平台 token；本会话在 ACP fallback 下复现 review 流程。
