# Pre-Tests: clean 态收敛双平台 develop
- issue_id: I-20261211T075636Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: clean 态下纯快进式平台 develop 漂移被自动收敛
- acceptance_target: raw 验收「wt-create 不再因平台分叉死锁」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 临时双 bare remote，origin 前进一提交、github 落后、followthrough clean，运行 develop-push attempt 断言两远端收敛
- target_environment: fix/raw-20261211T075636Z-develop-push-platform-sync
- required_evidence: OK_PLATFORM_DRIFT_REPAIRED / OK_FOLLOWTHROUGH_STAYED_CLEAN
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/develop-push-platform-sync/raw-20261211T075636Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-develop-push-platform-drift.py
- expected_output: OK_PLATFORM_DRIFT_REPAIRED / OK_FOLLOWTHROUGH_STAYED_CLEAN
- expected_RED_output: AssertionError: develop_push_followthrough_platform_sync marker missing
- actual_RED_output: AssertionError: develop_push_followthrough_platform_sync marker missing
- actual_output: OK_PLATFORM_DRIFT_REPAIRED / OK_FOLLOWTHROUGH_STAYED_CLEAN
- evidence_file: docs/B2-docs/runtime/develop-push-platform-sync/raw-20261211T075636Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 clean 态直接 skipped、远端不收敛；修复后 platform_sync 输出且远端一致。

## Unit
- acceptance_target: clean 态分支的平台收敛单命令验证
- testing_layer: unit
- target_environment: fix/raw-20261211T075636Z-develop-push-platform-sync
- required_evidence: AT-001 断言输出
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/unit/test-develop-push-platform-drift.py` 两行 OK_* 全绿。

## Integration
- acceptance_target: 真实双平台 develop refs 收敛
- testing_layer: integration
- target_environment: test-pre-merge-20261211T075636Z-develop-push-platform-sync
- required_evidence: AT-001 在 test-pre-merge 工位重跑的证据收据
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 在 dev green；merge 到 test-pre-merge 后重跑确认。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级，wt-create 不再卡死
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据绑定 HEAD
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后，develop 的 runtime 含 clean 态收敛逻辑。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 修复只在 clean 态增加受控快进/推送；functional AT-001 用真实双 bare remote 覆盖唯一改动面，无需外部 token。
