# Pre-Tests: mktemp 字面 /tmp 模板
- issue_id: I-20261202T060135Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 三处生产 mktemp 使用字面 /tmp 模板
- acceptance_target: TMPDIR 带盘符时不再生成非法删除路径
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 脚本静态检查
- required_evidence: 1 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/feedback-safe-delete/raw-20261202T060135Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-mktemp-safe.py
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed
- actual_RED_output: SUMMARY: 0 ok, 1 failed（基线含 mktemp -t / TMPDIR）
- actual_output: SUMMARY: 1 ok, 0 failed
- evidence_file: docs/B2-docs/command-wrapper/feedback-safe-delete/raw-20261202T060135Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言三处均为 mktemp /tmp/... 且无 mktemp -t / ${TMPDIR:-/tmp}
- red_how: fix — 基线存在违规模板，必 RED。

## Unit
- acceptance_target: mktemp 模板契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-feedback-mktemp-safe-01.sh

## Integration
- acceptance_target: CP-001 规则一致
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-feedback-mktemp-safe.py

## End-to-End
- acceptance_target: Windows TMPDIR 不再拦截
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: 无违规模板
- blocker_taxonomy: execution_pending_or_failed
1. grep -rn 'mktemp -t\|TMPDIR' docs/system/workspace/scripts/worktree/wt-create

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
