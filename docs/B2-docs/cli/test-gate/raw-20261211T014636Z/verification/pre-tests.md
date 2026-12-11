# Pre-Tests: test-gate run `--` argv fidelity
- issue_id: I-20261211T014636Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `freely test-gate run -- <cmd...>` 复合命令不挂起、rc 真实写回
- acceptance_target: raw 验收「`--` 后命令保留 argv 边界」
- testing_layer: end-to-end
- surface_kind: end-to-end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 同一测试脚本对未修基线与修复工位执行；以 -- bash -c 'python3 -c ... && python3 -c ...' 传入复合命令，断言不超时、rc=0、evidence 写入
- target_environment: test-pre-merge-20261211T014636Z-test-gate-double-dash-argv
- required_evidence: 测试脚本全部 PASS，含真实 CLI 执行证据日志
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/test-gate/raw-20261211T014636Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-gate-double-dash.py --project <tree>
- expected_output: `SUMMARY: 3 ok, 0 failed`
- expected_RED_output: `SUMMARY: 1 ok, 2 failed`（S3 回归项基线即通过）
- actual_RED_output: 未修 develop 基线：`[FAIL] S1`、`[FAIL] S2`、`[PASS] S3`；`SUMMARY: 1 ok, 2 failed`
- actual_output: 修复工位：`[PASS] S1`、`[PASS] S2`、`[PASS] S3`；`SUMMARY: 3 ok, 0 failed`
- evidence_file: docs/B2-docs/cli/test-gate/raw-20261211T014636Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 未修基线用 `-- bash -c '... && ...'` 会因 `$*` 扁平化挂起/失败

### acceptance-2
- id: AT-002
- requirement: `--command` 仍优先，含空格 argv 保真
- acceptance_target: raw 验收「不降级既有 --command 行为」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 断言 --command 存在时 -- 后参数被忽略；断言含空格单参数经 -- 传入后作为单个 argv
- target_environment: test-pre-merge-20261211T014636Z-test-gate-double-dash-argv
- required_evidence: test_command rc=0、SUMMARY 全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/test-gate/raw-20261211T014636Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-test-gate-double-dash.py --project <tree>
- expected_output: `SUMMARY: 3 ok, 0 failed`
- expected_RED_output: `SUMMARY: 1 ok, 2 failed`（S3 回归项基线即通过）
- actual_RED_output: 未修 develop 基线：`[FAIL] S1`、`[FAIL] S2`、`[PASS] S3`；`SUMMARY: 1 ok, 2 failed`
- actual_output: 修复工位：`[PASS] S1`、`[PASS] S2`、`[PASS] S3`；`SUMMARY: 3 ok, 0 failed`
- evidence_file: docs/B2-docs/cli/test-gate/raw-20261211T014636Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 未修基线 argv 被拆分导致含空格参数失败
