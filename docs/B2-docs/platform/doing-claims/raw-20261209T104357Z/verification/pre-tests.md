# Pre-Tests: doing 归属判定与授权释放
- issue_id: I-20261209T104357Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 归属按本地 claims + session 判定
- acceptance_target: raw 验收「本地无记录→别人；session 相等→自己；不等→别人；无法判定→自己」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 用临时 FREELY_PROJECT_ROOT 构造四种 claim 记录，断言 claim_ownership_decision 结果
- target_environment: test-pre-merge-20261209T104357Z-doing-claim-ownership
- required_evidence: 单测通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claims/raw-20261209T104357Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-claim-ownership.py
- expected_output: `[ok] ownership decisions`，全部用例 PASS
- expected_RED_output: `[FAIL]` 基线无 claim_ownership_decision
- actual_RED_output: `FAILED (failures=1, errors=5)` — 基线无 claim_ownership_decision
- actual_output: `Ran 6 tests ... OK`
- evidence_file: docs/B2-docs/platform/doing-claims/raw-20261209T104357Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线无归属判定函数，测试报错

### acceptance-2
- id: AT-002
- requirement: 未授权不能释放别人的 doing
- acceptance_target: raw 验收「本地无记录且未授权→阻塞」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 无本地记录时调用 release_doing，断言 blocked=True 且 failures.ownership
- target_environment: fix/raw-20261209T104357Z-doing-claim-ownership
- required_evidence: 单测通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claims/raw-20261209T104357Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-claim-ownership.py
- expected_output: `[ok] unauthorized release blocked`，全部用例 PASS
- expected_RED_output: 基线无门禁，测试报错
- actual_RED_output: `AssertionError: None is not true` — 基线无释放门禁
- actual_output: `Ran 6 tests ... OK`
- evidence_file: docs/B2-docs/platform/doing-claims/raw-20261209T104357Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 基线无门禁

## Unit
- acceptance_target: 归属判定与释放门禁
- testing_layer: unit
- target_environment: fix/raw-20261209T104357Z-doing-claim-ownership
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-doing-claim-ownership.py` 覆盖四场景。

## Integration
- acceptance_target: handoff 改绑后接收方读到自己
- testing_layer: integration
- target_environment: test-pre-merge-20261209T104357Z-doing-claim-ownership
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行同一测试确认 handoff 语义。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T104357Z-doing-claim-ownership → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 归属判定为本地状态逻辑，无需平台凭证即可验证；平台标签释放由门禁收据验证
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
