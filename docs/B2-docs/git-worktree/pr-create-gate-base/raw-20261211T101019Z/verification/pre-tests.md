# Pre-Tests: I-20261211T101019Z-A
- issue_id: I-20261211T101019Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: develop dirty 或 ff 失败时 gate 基线切到 origin ref；三处 gate range 使用新基线
- acceptance_target: raw 期望：不误报 foreign raw
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 静态解析 pr-create-guarded 含 _gate_base 声明、dirty 分支切换、三处 --range 使用 _gate_base；bash -n 通过
- target_environment: fix/raw-20261211T101019Z-pr-create-stale-ref
- required_evidence: 三行 OK + bash -n
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/pr-create-gate-base/raw-20261211T101019Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-pr-create-gate-base.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: FAIL gate base variable declared
- actual_RED_output: FAIL gate base variable declared
- evidence_file: docs/B2-docs/git-worktree/pr-create-gate-base/raw-20261211T101019Z/verification/test-evidence/acceptance-1.log
- actual_output: SUMMARY: 3 ok, 0 failed
- red-green-status: green
- status: passed
- red_how: fix — 引入 _gate_base，dirty/ff 失败时切 origin ref，三处 range 改用该变量。

## Unit
- acceptance_target: 基线切换结构断言
- testing_layer: unit
- target_environment: fix/raw-20261211T101019Z-pr-create-stale-ref
- required_evidence: AT-001 三行 OK + bash -n
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/unit/test-pr-create-gate-base.py 三行 OK。

## Integration
- acceptance_target: dirty develop 场景实测
- testing_layer: integration
- target_environment: test-pre-merge-20261211T101019Z-pr-create-stale-ref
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
- real_environment_reason: 本会话在 dirty develop + 落后 origin 场景实测误报；修复为脚本控制流调整，不依赖平台 token。
