# Pre-Tests: doing 认领标签生命周期
- issue_id: I-20261207T070858Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: canonical_projection 排除 doing 标签，其它标签仍比较
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261207T070858Z-doing-release-on-close
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 构造含 doing 的 labels 投影
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-label-consistency.py -v
- expected_output: OK
- expected_RED_output: AssertionError: 'doing' unexpectedly found
- actual_RED_output: RED confirmed (assertion failed before fix)
- actual_output: GREEN — test passed
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前投影含 doing，断言必失败。

### acceptance-2
- id: AT-002
- requirement: Gitee update 转发 labels
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261207T070858Z-doing-release-on-close
- required_evidence: shell 测试 PASS
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: stub _gitee_cli 捕获参数
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/verification/test-evidence/at-002.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-gitee-update-labels-01.sh
- expected_output: "[PASS] gitee update forwards labels"
- expected_RED_output: "[FAIL] gitee update missing labels"
- actual_RED_output: RED confirmed (assertion failed before fix)
- actual_output: GREEN — test passed
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前未传 labels，断言必失败。

### acceptance-3
- id: AT-003
- requirement: issue-sync close 成功后释放 doing，且既有 adapter 测试不回归
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T070858Z-doing-release-on-close
- required_evidence: 代码断言 + 既有测试 OK
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言 cmd-close.sh 含 release-doing；跑既有 adapter 测试
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/verification/test-evidence/at-003.log
- test_command: |
  grep -q 'release-doing' bin/issue-sync.d/cmd-close.sh &&
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-github-rest-fallback.py &&
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-raw-identity.py
- expected_output: OK
- expected_RED_output: 基线（不要求 RED）
- actual_RED_output: 基线通过
- actual_output: GREEN — grep + adapter tests passed
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线 + 关闭释放静态断言。

## Unit
1. AT-001/AT-002: 运行两项回归。
- acceptance_target: 投影与标签写路径
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 通过
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-003: 关闭释放静态断言。
- acceptance_target: 关闭生命周期
- testing_layer: integration
- target_environment: test-pre-merge-20261207T070858Z-doing-release-on-close
- required_evidence: grep 命中
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 既有 adapter 测试。
- acceptance_target: adapter 不回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T070858Z-doing-release-on-close
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: stub 单测与静态断言，不需真实网络。
