# Pre-Tests: raw 对账投影行归一化
- issue_id: I-20261201T064305Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: phase_state 表行漂移不产生 fingerprint 分叉
- acceptance_target: phase absorbed vs proposed（同 state=closed）同一 fingerprint
- testing_layer: unit
- target_environment: test-pre-merge-20261201T064305Z-raw-reconciliation-projection-rows
- required_evidence: canonical_projection fingerprint 相等
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-reconciliation-projection-rows/raw-20261201T064305Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-reconciliation-projection-rows.py at-001
- expected_output: PASS at-001: phase_state projection row does not split replicas
- expected_RED_output: FAIL at-001: phase_state projection row does not split replicas
- actual_RED_output: FAIL at-001: phase_state projection row does not split replicas
- actual_output: ok phase_state projection row does not split replicas
- evidence_file: docs/B2-docs/gate/raw-reconciliation-projection-rows/raw-20261201T064305Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前 phase_state/canonical 严格比较，fingerprint 分叉

### acceptance-AT-002
- id: AT-002
- requirement: canonical 表行漂移不产生分叉
- acceptance_target: canonical none vs I-...（同 state）同一 fingerprint
- testing_layer: unit
- target_environment: test-pre-merge-20261201T064305Z-raw-reconciliation-projection-rows
- required_evidence: fingerprint 相等
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-reconciliation-projection-rows/raw-20261201T064305Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-reconciliation-projection-rows.py at-002
- expected_output: PASS at-002: canonical projection row does not split replicas
- expected_RED_output: FAIL at-002: canonical projection row does not split replicas
- actual_RED_output: FAIL at-002: canonical projection row does not split replicas
- actual_output: ok canonical projection row does not split replicas
- evidence_file: docs/B2-docs/gate/raw-reconciliation-projection-rows/raw-20261201T064305Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前 canonical 严格比较，fingerprint 分叉

### acceptance-AT-003
- id: AT-003
- requirement: 真 open/closed 分歧仍检出（安全）
- acceptance_target: state open vs closed → 不同 fingerprint 且 reconcile 无误报
- testing_layer: integration
- target_environment: test-pre-merge-20261201T064305Z-raw-reconciliation-projection-rows
- required_evidence: 真分歧 fingerprint 不同 + reconcile ok 于 stale 投影
- evidence_level: real_env
- artifact_ref: docs/B2-docs/gate/raw-reconciliation-projection-rows/raw-20261201T064305Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-reconciliation-projection-rows.py at-003
- expected_output: PASS at-003: true state divergence still detected + reconcile ok on stale projections
- expected_RED_output: (safety guard — 安全断言，修复前后都应部分通过)
- actual_RED_output: ok true state divergence + FAIL reconcile (content_diverged)
- actual_output: ok true state divergence + ok reconcile
- evidence_file: docs/B2-docs/gate/raw-reconciliation-projection-rows/raw-20261201T064305Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: passed
- red_how: 真 state 分歧靠独立 state 字段；reconcile 的 ok 断言修复前失败（content_diverged）

## Unit
- acceptance_target: 投影行归一化 + state 独立
- testing_layer: unit
- target_environment: test-pre-merge-20261201T064305Z-raw-reconciliation-projection-rows
- required_evidence: AT-001/AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-raw-reconciliation-projection-rows.py at-001`（证据 at-001.log）。

## Integration
- acceptance_target: stale 投影不误报 reconcile
- testing_layer: integration
- target_environment: test-pre-merge-20261201T064305Z-raw-reconciliation-projection-rows
- required_evidence: AT-003 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-raw-reconciliation-projection-rows.py at-003`（证据 at-003.log）。

## End-to-End
- acceptance_target: absorbed raw 过 pr-create 不再 content_diverged
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261201T064305Z-raw-reconciliation-projection-rows → develop merge chain
- required_evidence: full test + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 运行完整 test-raw-reconciliation-projection-rows.py + test-updated-row-reconciliation.py。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实加载 raw_reconciliation 模块做 canonical_projection/reconcile，非 mock