# Pre-Tests: 已知 platform_ids 直查
- issue_id: I-20261207T212131Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: read_local_platform_ids 从本地 raw 读已知 id
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261207T212131Z-gitee-search-enum-hang
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 临时 raw 文档含 platform_ids，断言读出
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-search-known-id.py -v
- expected_output: OK
- expected_RED_output: AttributeError: read_local_platform_ids
- actual_RED_output: RED confirmed (helper missing / search called / full list called)
- actual_output: GREEN — test passed
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 函数不存在，断言必失败。

### acceptance-2
- id: AT-002
- requirement: _discover_one 有已知 id 时直查，不触发全量 search
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261207T212131Z-gitee-search-enum-hang
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: stub handler，search 抛错，断言 discover 走 fetch
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gitee-search-known-id.py -v
- expected_output: OK
- expected_RED_output: AssertionError (search called)
- actual_RED_output: RED confirmed (helper missing / search called / full list called)
- actual_output: GREEN — test passed
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前必调 search，断言失败。

### acceptance-3
- id: AT-003
- requirement: title normalize 有 raw_key 时用已知 id，不全量 list
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261207T212131Z-gitee-search-enum-hang
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: FakeAdapter 记录调用
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-normalize-known-id.py -v
- expected_output: OK
- expected_RED_output: AssertionError (full list called)
- actual_RED_output: RED confirmed (helper missing / search called / full list called)
- actual_output: GREEN — test passed
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前全量 list，断言失败。

### acceptance-4
- id: AT-004
- requirement: 无已知 id 回退原路径；既有测试不回归
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T212131Z-gitee-search-enum-hang
- required_evidence: 全部 OK
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 删本地文档测回退；跑既有 adapter 测试
- artifact_ref: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/verification/test-evidence/at-004.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-gitee-search-known-id.py &&
  python3 docs/system/workspace/scripts/tests/test-normalize-known-id.py &&
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-github-rest-fallback.py &&
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-raw-identity.py
- expected_output: OK
- expected_RED_output: 基线通过
- actual_RED_output: 基线通过
- actual_output: GREEN — all OK
- evidence_file: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-001..003: 运行回归单测。
- acceptance_target: 直查路径
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002/AT-003: discover 与 normalize 快速路径。
- acceptance_target: 全量枚举消除
- testing_layer: integration
- target_environment: test-pre-merge-20261207T212131Z-gitee-search-enum-hang
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-004: 回退与既有回归。
- acceptance_target: 语义保持
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T212131Z-gitee-search-enum-hang
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: stub 单测，不需真实网络。
