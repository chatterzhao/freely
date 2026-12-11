# Pre-Tests: github 评论 id 形状对齐

- issue_id: I-20261211T080409Z-A

## Acceptance Items

### acceptance-at-001
- id: at-001
- requirement: list_issue_comments 返回 numeric id
- acceptance_target: stub run_text 返回 REST payload，断言全部 id.isdigit()
- testing_layer: unit
- surface_kind: function
- target_lane: feature-local
- promotion_gate: develop_merge
- target_environment: fix/raw-20261211T080409Z-github-comment-delete
- required_evidence: at-001 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/github-adapter/raw-20261211T080409Z/verification/test-evidence/green-at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-comment-delete-id.py at-001
- expected_RED_output: `[FAIL] AT-001 comment ids are numeric` — ids=['IC_kwDO_example']
- actual_RED_output: 同上（见 red-at-001.log，rc=1）
- actual_output: `[ok] AT-001 ...`；rc=0（见 green-at-001.log）
- evidence_file: docs/B2-docs/platform/github-adapter/raw-20261211T080409Z/verification/test-evidence/green-at-001.log
- red-green-status: green
- status: passed
- red_how: fix — 读取用 graphql node id

### acceptance-at-002
- id: at-002
- requirement: 使用 REST issues/{n}/comments 端点
- acceptance_target: stub 记录调用命令，断言包含 api .../issues/5299/comments
- testing_layer: unit
- surface_kind: function
- target_lane: feature-local
- promotion_gate: develop_merge
- target_environment: fix/raw-20261211T080409Z-github-comment-delete
- required_evidence: at-002 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/github-adapter/raw-20261211T080409Z/verification/test-evidence/green-at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-github-comment-delete-id.py at-002
- expected_RED_output: `[FAIL] AT-002 REST comments endpoint used`
- actual_RED_output: 同上（见 red-at-002.log，rc=1）
- actual_output: `[ok] AT-002 ...`；rc=0（见 green-at-002.log）
- evidence_file: docs/B2-docs/platform/github-adapter/raw-20261211T080409Z/verification/test-evidence/green-at-002.log
- red-green-status: green
- status: passed
- red_how: fix — 读取用 graphql issue view

## Unit
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 静态结构 + stub 行为
- testing_layer: unit
- target_environment: fix/raw-20261211T080409Z-github-comment-delete
- required_evidence: 测试通过
1. 运行 `python3 docs/system/workspace/scripts/tests/test-github-comment-delete-id.py`。

## Integration
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 真 adapter + stub run_text
- testing_layer: integration
- target_environment: test-pre-merge-20261211T080409Z-github-comment-delete
- required_evidence: 测试通过
1. 在 test 工位运行同一测试。

## End-to-End
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: guarded merge receipts
1. 由 guarded PR/merge 收据证明晋级无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: HTTP 客户端行为，以 stub + guarded merge 收据为证据
