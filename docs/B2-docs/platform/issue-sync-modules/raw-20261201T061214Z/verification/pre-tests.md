# Pre-Tests: issue-sync frontmatter Windows 安全
- issue_id: I-20261201T061214Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: frontmatter 读写在 MSYS 路径下安全
- acceptance_target: Windows worktree 可正确读取 platform_ids
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 静态检查 + 真实读取
- required_evidence: 1 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/issue-sync-modules/raw-20261201T061214Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-sync-fm-windows.py
- expected_output: SUMMARY: 1 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 1 failed
- actual_RED_output: SUMMARY: 0 ok, 1 failed（基线用 CLI --file 且吞错误）
- actual_output: SUMMARY: 1 ok, 0 failed
- evidence_file: docs/B2-docs/platform/issue-sync-modules/raw-20261201T061214Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 _fm_get/_fm_has_key 用 stdin，_fm_set 用 _py_path，且无 2>/dev/null 吞错
- red_how: fix — 基线不符，必 RED。

## Unit
- acceptance_target: frontmatter helper 契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-issue-sync-fm-windows-01.sh

## Integration
- acceptance_target: 真实读取 platform_ids
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-issue-sync-fm-windows.py

## End-to-End
- acceptance_target: Windows worktree 双平台写
- testing_layer: end-to-end
- target_environment: 静态检查
- required_evidence: helper 正确
- blocker_taxonomy: execution_pending_or_failed
1. grep -n 'stdin.buffer.read' bin/issue-sync.d/lib-frontmatter.sh

## Real-Environment
- real_environment_status: pass
- real_environment_reason: test-pre-merge 工位绑定 HEAD 执行测试全绿。
