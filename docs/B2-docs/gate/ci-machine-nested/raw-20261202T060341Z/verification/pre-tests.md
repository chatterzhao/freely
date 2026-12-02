# Pre-Tests — I-20261202T060341Z-A
- issue_id: I-20261202T060341Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `bin/test-all --ci` 在 test-pre-merge 工位 rc=0；CI_CORE 仍为 69 个成员，未移除/未放宽断言
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261202T060341Z-ci-machine-nested-test
- test_command: bash bin/test-all --ci
- expected_output: "SUMMARY: 69 ok, 0 failed"
- expected_RED_output: "修复前嵌套全量运行导致多个用例 timeout/failed，rc=1"
- actual_RED_output: "054157Z 工位 2026-12-02 05:01Z：64 ok / 5 failed，含嵌套负载导致的 prune 60s timeout、t-projection-01、t-exit-04、t-lock-04"
- actual_output: "test-pre-merge HEAD f17294fb4：SUMMARY: 69 ok, 0 failed, known-broken=599；test-gate TEST_STATUS=completed / TEST_EXIT_CODE=0（2026-12-02T11:03:21Z，EVIDENCE_SHA256=8a9b08c1...）"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/ci-machine-nested/raw-20261202T060341Z/verification/test-evidence/AT-001-test-all.log
- promotion_gate: develop_merge
