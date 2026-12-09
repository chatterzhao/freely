# Pre-Tests: wt-create develop 同步修复
- issue_id: I-20261130T114703Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: checked-out develop 用 merge --ff-only 且先 dirty preflight
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261130T114703Z-wt-create-develop-sync
- required_evidence: contract OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 静态断言同步块含 merge --ff-only 与分支判定及 dirty preflight
- artifact_ref: docs/B2-docs/worktree-lifecycle/wt-create-develop-sync/raw-20261130T114703Z/verification/test-evidence/at-001.log
- test_command: bash docs/system/workspace/scripts/tests/test-wt-create-develop-sync.sh
- expected_output: OK
- expected_RED_output: FAIL
- actual_RED_output: RED confirmed
- actual_output: GREEN — OK
- evidence_file: docs/B2-docs/worktree-lifecycle/wt-create-develop-sync/raw-20261130T114703Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧实现用 update-ref，断言必失败。

### acceptance-2
- id: AT-002
- requirement: 非 checkout 分支保留 update-ref 且语法合法
- acceptance_target: AC-2/3
- testing_layer: integration
- target_environment: test-pre-merge-20261130T114703Z-wt-create-develop-sync
- required_evidence: contract OK + bash -n
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1
- case_design: 断言 else 分支保留 update-ref；bash -n
- artifact_ref: docs/B2-docs/worktree-lifecycle/wt-create-develop-sync/raw-20261130T114703Z/verification/test-evidence/at-001.log
- test_command: bash docs/system/workspace/scripts/tests/test-wt-create-develop-sync.sh
- expected_output: OK
- expected_RED_output: FAIL
- actual_RED_output: RED confirmed
- actual_output: GREEN — OK
- evidence_file: docs/B2-docs/worktree-lifecycle/wt-create-develop-sync/raw-20261130T114703Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 新增语义断言。

## Unit
1. AT-001/002: ref 同步契约。
- acceptance_target: 受保护分支同步
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002: dirty preflight。
- acceptance_target: 保护分支洁净
- testing_layer: integration
- target_environment: test-pre-merge-20261130T114703Z-wt-create-develop-sync
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-001: 远端前进后主工作树仍 CLEAN。
- acceptance_target: 工位创建
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261130T114703Z-wt-create-develop-sync
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 契约脚本 + bash -n。
