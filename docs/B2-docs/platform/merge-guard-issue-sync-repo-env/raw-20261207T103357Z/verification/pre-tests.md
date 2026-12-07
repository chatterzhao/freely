# Pre-Tests: GitHub repo 显式环境回退
- issue_id: I-20261207T103357Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: GH_REPO 显式设置且探测失败时 _repo 返回 GH_REPO
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261207T103357Z-merge-guard-issue-sync-repo
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: stub detect_repo 返回空，设置 GH_REPO
- artifact_ref: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-repo-env-fallback.py -v
- expected_output: OK
- expected_RED_output: AssertionError: '' != 'chatterzhao/freely'
- actual_RED_output: AssertionError: '' != 'chatterzhao/freely'
- actual_output: OK (2 tests)
- evidence_file: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前实现忽略 GH_REPO，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 无 GH_REPO 时仍使用既有探测
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261207T103357Z-merge-guard-issue-sync-repo
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 清除 GH_REPO，stub 探测返回固定值
- artifact_ref: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-repo-env-fallback.py -v
- expected_output: OK
- expected_RED_output: 基线通过
- actual_RED_output: 基线通过
- actual_output: OK (既有 adapter 测试)
- evidence_file: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

### acceptance-3
- id: AT-003
- requirement: 既有 adapter 测试不回归
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T103357Z-merge-guard-issue-sync-repo
- required_evidence: 既有测试 OK
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 运行既有 REST fallback 与 raw identity 测试
- artifact_ref: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-github-rest-fallback.py &&
  python3 docs/system/workspace/scripts/tests/test-platform-adapter-raw-identity.py
- expected_output: OK
- expected_RED_output: 基线通过
- actual_RED_output: 基线通过
- actual_output: OK (既有 adapter 测试)
- evidence_file: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-001/AT-002: 运行 repo env 单测。
- acceptance_target: repo 解析
- testing_layer: unit
- target_environment: feature-local
- required_evidence: unittest ok
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: 保留既有探测路径。
- acceptance_target: 既有行为
- testing_layer: integration
- target_environment: test-pre-merge-20261207T103357Z-merge-guard-issue-sync-repo
- required_evidence: unittest ok
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 既有 adapter 测试。
- acceptance_target: adapter 不回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T103357Z-merge-guard-issue-sync-repo
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯 stub 单测，不需真实网络。
