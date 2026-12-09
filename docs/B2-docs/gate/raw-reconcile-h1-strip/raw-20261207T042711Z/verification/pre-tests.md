# Pre-Tests: feedback 本地 body 归一
- issue_id: I-20261207T042711Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: feedback 形式（含 H1）本地 body 与 platform 投影同 fingerprint
- acceptance_target: local（含 # title H1）fingerprint == platform（无 H1）
- testing_layer: unit
- target_environment: test-pre-merge-20261207T042711Z-raw-reconcile-h1-strip
- required_evidence: 两 fingerprint 相等
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-reconcile-h1-strip/raw-20261207T042711Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-reconcile-h1-strip.py at-001
- expected_output: ok local H1 (feedback form) canonicalises to platform fingerprint
- expected_RED_output: FAIL local H1 (feedback form) canonicalises to platform fingerprint
- actual_RED_output: FAIL local H1 (feedback form) canonicalises to platform fingerprint
- actual_output: ok local H1 (feedback form) canonicalises to platform fingerprint
- evidence_file: docs/B2-docs/gate/raw-reconcile-h1-strip/raw-20261207T042711Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前 _body 未 strip H1，fingerprint 分叉

### acceptance-AT-002
- id: AT-002
- requirement: 真 human body 变化仍检出
- acceptance_target: 改 body 文本 → fingerprint 不同
- testing_layer: unit
- target_environment: test-pre-merge-20261207T042711Z-raw-reconcile-h1-strip
- required_evidence: fingerprint 不同
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/raw-reconcile-h1-strip/raw-20261207T042711Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-raw-reconcile-h1-strip.py at-002
- expected_output: ok human body change still diverges
- expected_RED_output: (safety guard)
- actual_RED_output: ok human body change still diverges
- actual_output: ok human body change still diverges
- evidence_file: docs/B2-docs/gate/raw-reconcile-h1-strip/raw-20261207T042711Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 安全断言，修复前后都应通过

## Unit
- acceptance_target: _body 内联 strip_local_h1 语义
- testing_layer: unit
- target_environment: test-pre-merge-20261207T042711Z-raw-reconcile-h1-strip
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-raw-reconcile-h1-strip.py at-001`（证据 at-001.log）。

## Integration
- acceptance_target: 真分歧保留
- testing_layer: integration
- target_environment: test-pre-merge-20261207T042711Z-raw-reconcile-h1-strip
- required_evidence: AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-raw-reconcile-h1-strip.py at-002`（证据 at-002.log）。

## End-to-End
- acceptance_target: feedback 创建的 raw 不再永久 diverged
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T042711Z-raw-reconcile-h1-strip → develop merge chain
- required_evidence: AT-001 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-001 覆盖（真实加载 raw_reconciliation 模块做 canonical_projection）。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实加载模块 + canonical_projection，非 mock