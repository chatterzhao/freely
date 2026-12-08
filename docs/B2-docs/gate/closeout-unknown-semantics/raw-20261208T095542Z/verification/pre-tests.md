# Pre-Tests: closeout unknown + evidence 路径修复
- issue_id: I-20261208T095542Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: PR 读取失败返回 None（unknown）
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T095542Z-closeout-gate-unknown-semantics
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: mock gh 失败断言 _open_pr_to_develop 返回 None
- artifact_ref: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-closeout-unknown-evidence-fix.py -v
- expected_output: OK
- expected_RED_output: AssertionError (False is not None)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3/3 tests OK
- evidence_file: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧实现返回 False，断言 None 必失败。

### acceptance-2
- id: AT-003
- requirement: HARD_EXCLUDED 分段前缀，docs/B2-docs issue 文档不误伤
- acceptance_target: AC-3
- testing_layer: unit
- target_environment: test-pre-merge-20261208T095542Z-closeout-gate-unknown-semantics
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: runtime/daemon.sh 命中；docs/B2-docs/runtime/.../I-x.md 不命中
- artifact_ref: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-closeout-unknown-evidence-fix.py -v
- expected_output: OK
- expected_RED_output: AssertionError (helper missing)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3/3 tests OK
- evidence_file: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧实现子串匹配，分段断言必失败。

### acceptance-3
- id: AT-004
- requirement: sensitive glob ** 正确匹配深层路径
- acceptance_target: AC-4
- testing_layer: integration
- target_environment: test-pre-merge-20261208T095542Z-closeout-gate-unknown-semantics
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: docs/B2-docs/**/verification/ 命中深层 pre-tests；issue 文档不命中
- artifact_ref: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/verification/test-evidence/at-004.log
- test_command: python3 docs/system/workspace/scripts/tests/test-closeout-unknown-evidence-fix.py -v
- expected_output: OK
- expected_RED_output: AssertionError (helper missing)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 3/3 tests OK
- evidence_file: docs/B2-docs/gate/closeout-unknown-semantics/raw-20261208T095542Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧解析不生效，深层路径断言必失败。

## Unit
1. AT-001/003: 契约单测。
- acceptance_target: gate 与路径语义
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-004: glob 匹配。
- acceptance_target: evidence 判定
- testing_layer: integration
- target_environment: test-pre-merge-20261208T095542Z-closeout-gate-unknown-semantics
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 关单三态回归。
- acceptance_target: closeout gate
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T095542Z-closeout-gate-unknown-semantics
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约单测 + 真实 gate 模块加载验证。
