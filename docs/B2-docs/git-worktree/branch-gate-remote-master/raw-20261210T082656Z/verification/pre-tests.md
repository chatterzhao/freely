# Pre-Tests: I-20261210T082656Z-A
- issue_id: I-20261210T082656Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: master 提示按本地分支存在性分支；远端-only 不提示必然失败的 git branch -m
- acceptance_target: raw 期望：远端 master 不误导
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 静态解析 freely 的 master 提示块含 show-ref 本地存在性判断与远端说明；bash -n 通过
- target_environment: fix/raw-20261210T082656Z-branch-gate-remote-master
- required_evidence: 三行 OK + bash -n
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/branch-gate-remote-master/raw-20261210T082656Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-branch-gate-remote-master.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: FAIL checks local master before suggesting rename
- actual_RED_output: FAIL checks local master before suggesting rename
- evidence_file: docs/B2-docs/git-worktree/branch-gate-remote-master/raw-20261210T082656Z/verification/test-evidence/acceptance-1.log
- actual_output: SUMMARY: 3 ok, 0 failed
- red-green-status: green
- status: passed
- red_how: fix — 提示块加 show-ref 本地存在性判断，远端-only 给平台侧指引。

## Unit
- acceptance_target: 提示块结构断言
- testing_layer: unit
- target_environment: fix/raw-20261210T082656Z-branch-gate-remote-master
- required_evidence: AT-001 三行 OK + bash -n
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-branch-gate-remote-master.py 三行 OK。

## Integration
- acceptance_target: init 实测
- testing_layer: integration
- target_environment: test-pre-merge-20261210T082656Z-branch-gate-remote-master
- required_evidence: test 工位重跑 AT-001 green
- blocker_taxonomy: execution_pending_or_failed
1. test 工位重跑 AT-001 green。

## End-to-End
- acceptance_target: 沿 fix → develop 晋级
- testing_layer: end_to_end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后 develop 含修复。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯 CLI 提示结构断言，不依赖平台 token；门禁强度未变。
