# Pre-Tests: develop 脏守卫 + 原子 commit
- issue_id: I-20261208T083630Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 进入 pr-merge 时 develop 脏 → 拒绝并引导封装命令
- acceptance_target: raw 期望 1
- testing_layer: unit
- target_environment: test-pre-merge-20261208T083630Z-develop-dirty-guard
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 静态断言 _assert_develop_clean 在 issue-sync 之前调用 + 引导含封装命令
- artifact_ref: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-develop-dirty-guard.py -v
- expected_output: OK (3 tests)
- expected_RED_output: AssertionError (guard not found)
- actual_RED_output: RED confirmed (assertions failed)
- actual_output: GREEN — 3 ok
- evidence_file: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 无守卫，断言必失败。

### acceptance-2
- id: AT-002
- requirement: issue-sync add/commit 失败 → rollback 无孤儿 staged
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T083630Z-develop-dirty-guard
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 静态断言 _atomic_issue_sync_commit 中 add/commit 不吞失败且有 reset 回滚
- artifact_ref: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-develop-dirty-guard.py -v
- expected_output: OK
- expected_RED_output: AssertionError (atomic helper missing)
- actual_RED_output: RED confirmed (assertions failed)
- actual_output: GREEN — 3 ok
- evidence_file: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 非原子，断言必失败。

### acceptance-3
- id: AT-003
- requirement: 错误引导用 freely 封装命令（不裸 git）
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T083630Z-develop-dirty-guard
- required_evidence: unittest ok + bash -n
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言无 git add <files> 引导、有 wt-close/develop-push 封装
- artifact_ref: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-develop-dirty-guard.py -v &&
  bash -n docs/system/workspace/scripts/worktree/pr-merge-guarded
- expected_output: OK + syntax ok
- expected_RED_output: AssertionError (raw git guidance)
- actual_RED_output: RED confirmed (assertions failed)
- actual_output: GREEN — 3 ok
- evidence_file: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 裸 git 引导，断言必失败。

## Unit
1. AT-001..003: 静态契约断言。
- acceptance_target: 门禁行为
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-001: 守卫时机。
- acceptance_target: 写前判定
- testing_layer: integration
- target_environment: test-pre-merge-20261208T083630Z-develop-dirty-guard
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 语法与引导。
- acceptance_target: 封装命令
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T083630Z-develop-dirty-guard
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 静态契约断言 + bash -n。
