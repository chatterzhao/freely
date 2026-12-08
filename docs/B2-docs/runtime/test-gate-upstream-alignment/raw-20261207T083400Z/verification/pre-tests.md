# Pre-Tests: test-gate 上游对齐
- issue_id: I-20261207T083400Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 落后上游时拒绝跑测试并给出对齐/冲突引导
- acceptance_target: raw 期望 1/2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261207T083400Z-test-gate-upstream-alignment
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 临时 git repo 构造落后上游，断言 helper 非零且含引导；对齐后通过
- artifact_ref: docs/B2-docs/runtime/test-gate-upstream-alignment/raw-20261207T083400Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-gate-upstream-alignment.py -v
- expected_output: OK
- expected_RED_output: AssertionError: helper not found
- actual_RED_output: RED confirmed (helper not found)
- actual_output: GREEN — 2 ok
- evidence_file: docs/B2-docs/runtime/test-gate-upstream-alignment/raw-20261207T083400Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前无 helper，断言必失败。

### acceptance-2
- id: AT-002
- requirement: cmd_run 在跑测试前调用对齐检查
- acceptance_target: raw 期望 4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T083400Z-test-gate-upstream-alignment
- required_evidence: 静态断言通过
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言 cmd_run 中调用 helper
- artifact_ref: docs/B2-docs/runtime/test-gate-upstream-alignment/raw-20261207T083400Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-gate-upstream-alignment.py -v
- expected_output: OK
- expected_RED_output: 基线失败（helper 不存在）
- actual_RED_output: (RED 阶段填写)
- actual_output: (GREEN 阶段填写)
- evidence_file: docs/B2-docs/runtime/test-gate-upstream-alignment/raw-20261207T083400Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 同上 RED 覆盖。

## Unit
1. AT-001/AT-002: 运行上游对齐测试。
- acceptance_target: 对齐检查
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: git fixture 场景。
- acceptance_target: 落后/对齐两态
- testing_layer: integration
- target_environment: test-pre-merge-20261207T083400Z-test-gate-upstream-alignment
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-002: cmd_run 调用点。
- acceptance_target: 测试入口门禁
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T083400Z-test-gate-upstream-alignment
- required_evidence: 静态断言
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本地 git fixture，不需真实网络。
