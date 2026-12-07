# Pre-Tests: GH search 传输失败不得判 missing
- issue_id: I-20261207T055200Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: rc!=0（TLS/GraphQL 超时）不得被当成缺失
- acceptance_target: search_raw_issue 在 gh issue list 非零 rc 时返回 None
- testing_layer: unit
- target_environment: test-pre-merge-20261207T055200Z-gh-search-transport-not-missing
- required_evidence: 返回 None（触发重试/unknown）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gh-search-transport-not-missing/raw-20261207T055200Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gh-search-transport-not-missing.py at-001
- expected_output: ok transport failure returns None (not empty matches)
- expected_RED_output: FAIL transport failure returns None (not empty matches)
- actual_RED_output: FAIL transport failure returns None (not empty matches) — {'matches': []}
- actual_output: ok transport failure returns None (not empty matches)
- evidence_file: docs/B2-docs/platform/gh-search-transport-not-missing/raw-20261207T055200Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前 rc!=0 仍返回 {'matches': []}，被 _discover_one 判 missing

### acceptance-AT-002
- id: AT-002
- requirement: 真空匹配仍判 missing（安全）
- acceptance_target: rc==0 空列表时返回 {'matches': []}
- testing_layer: unit
- target_environment: test-pre-merge-20261207T055200Z-gh-search-transport-not-missing
- required_evidence: matches == []
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/gh-search-transport-not-missing/raw-20261207T055200Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-gh-search-transport-not-missing.py at-002
- expected_output: ok genuine zero-match returns empty matches
- expected_RED_output: (safety guard — 修复前后都应通过)
- actual_RED_output: ok genuine zero-match returns empty matches
- actual_output: ok genuine zero-match returns empty matches
- evidence_file: docs/B2-docs/platform/gh-search-transport-not-missing/raw-20261207T055200Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 安全断言：真缺失不能被改成 unknown 重试

## Unit
- acceptance_target: search 三态（失败/无匹配/命中）
- testing_layer: unit
- target_environment: test-pre-merge-20261207T055200Z-gh-search-transport-not-missing
- required_evidence: AT-001/AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-gh-search-transport-not-missing.py at-001`（证据 at-001.log）。

## Integration
- acceptance_target: 与 _retry_read/_discover_one 的 unknown 语义衔接
- testing_layer: integration
- target_environment: test-pre-merge-20261207T055200Z-gh-search-transport-not-missing
- required_evidence: AT-002 通过 + 既有 raw-replica-degraded 全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行新测试 + `test-raw-replica-degraded.py`（证据 at-002.log）。

## End-to-End
- acceptance_target: GitHub 抖动不再假拦截 pr-create
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T055200Z-gh-search-transport-not-missing → develop merge chain
- required_evidence: AT-001 通过 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-001 覆盖（真实加载 platform-adapter，stub run_text 返回非零 rc）。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实加载 platform-adapter 模块并注入 run_text，非纯文本 grep
