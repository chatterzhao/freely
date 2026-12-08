# Pre-Tests: PR 认领协调（pr_create_with_claim + 适配层参数）
- issue_id: I-20261208T073734Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: Gitee create_pr 透传 labels 参数（创建时原子打 doing）
- acceptance_target: raw AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T073734Z-pr-claim-doing
- required_evidence: 单测 stub 断言 POST body 含 labels
- evidence_level: mock
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T2
- case_design: Fake Gitee handler 记录 _api 调用，断言 create_pr(labels="doing") 透传到 POST /pulls body
- artifact_ref: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-create-with-claim.py -v
- expected_output: SUMMARY: all checks passed
- expected_RED_output: TypeError: create_pr() got unexpected kw 'labels'
- actual_RED_output: "create_pr unexpected keyword 'labels'（签名无 labels 参数）——RED 确认"
- actual_output: "test_gitee_create_pr_transparent_labels ... ok"
- evidence_file: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 修前 create_pr 无 labels 参数，调用即 TypeError。

### acceptance-2
- id: AT-002
- requirement: GitHub create→add_label(doing) 两步 + 二次查询可走通
- acceptance_target: raw AC-2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T073734Z-pr-claim-doing
- required_evidence: 单测 stub 断言 create 后调用 add_label 且二次查询
- evidence_level: mock
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T3
- case_design: Fake GitHub handler 记录 create/add_label/查询顺序，断言两步 + confirm
- artifact_ref: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-create-with-claim.py -v
- expected_output: SUMMARY: all checks passed
- expected_RED_output: AttributeError: module 'pa' has no attribute 'pr_create_with_claim'
- actual_RED_output: "pr_create_with_claim 缺失（AttributeError）——RED 确认"
- actual_output: "test_github_two_step_order ... ok（create 不带 label + add_label(doing)）"
- evidence_file: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 修前无 pr_create_with_claim，两步路径不成立。

### acceptance-3
- id: AT-003
- requirement: pr_create_with_claim 返回三态 acquired/claimed/degraded 正确，二次确认唯一持有
- acceptance_target: raw AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261208T073734Z-pr-claim-doing
- required_evidence: 单测三态断言通过
- evidence_level: mock
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T4
- case_design: 三组 stub（唯一持有/他人持有/平台不可读）断言三态
- artifact_ref: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-create-with-claim.py -v
- expected_output: SUMMARY: all checks passed
- expected_RED_output: AttributeError: pr_create_with_claim missing
- actual_RED_output: "pr_create_with_claim 缺失——RED 确认"
- actual_output: "test_acquired/claimed/degraded ... ok（三态正确）"
- evidence_file: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 修前无 pr_create_with_claim 必失败。

### acceptance-4
- id: AT-004
- requirement: 既有 PR 离线回归不破（test-pr-merge-lock-queue）
- acceptance_target: raw AC-4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T073734Z-pr-claim-doing
- required_evidence: 既有离线测试退出 0
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T5
- case_design: 串联运行新单测 + 既有 merge-lock-queue 离线测试，确认无回归
- artifact_ref: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/verification/test-evidence/at-004.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-create-with-claim.py && bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue
- expected_output: SUMMARY: all checks passed
- expected_RED_output: 基线：新单测失败
- actual_RED_output: 新单测 5 项失败（pr_create_with_claim 缺失）——RED 确认
- actual_output: "test-pr-create-with-claim 5 ok；test-pr-merge-lock-queue PASS"
- evidence_file: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 新单测 RED，串联即失败。

## Unit
1. AT-001/AT-002: 参数透传 + 两步认领 stub。
- acceptance_target: 适配层能力
- testing_layer: unit
- target_environment: feature-local
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## Integration
1. AT-003: 三态决策（stub）。
- acceptance_target: 认领三态
- testing_layer: integration
- target_environment: test-pre-merge-20261208T073734Z-pr-claim-doing
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
1. AT-004: 新单测 + 既有 merge-lock-queue 回归。
- acceptance_target: 无回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T073734Z-pr-claim-doing
- required_evidence: SUMMARY all checks passed
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 平台 API 用 stub/handler mock，不真实调 GitHub/Gitee；回归用离线 test-pr-merge-lock-queue。