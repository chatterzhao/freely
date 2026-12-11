# Pre-Tests: --json 模式抑制 dev banner
- issue_id: I-20261210T135832Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: --json 模式 stdout 可被 json.load 解析，且 stderr 无 dev banner
- acceptance_target: raw 验收「--json 模式下 stdout 只有 JSON」
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 真实子进程运行 bin/freely harness-status --json，分离两流，断言 stdout=json.loads 成功且 stderr 不含 banner
- target_environment: test-pre-merge-20261210T135832Z-json-banner
- required_evidence: 全部断言 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/harness-status/raw-20261210T135832Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-freely-json-banner-01.py
- expected_output: `SUMMARY: 3 ok, 0 failed`
- expected_RED_output: `SUMMARY: 2 ok, 1 failed`
- actual_RED_output: `SUMMARY: 2 ok, 1 failed`
- actual_output: `SUMMARY: 3 ok, 0 failed`
- evidence_file: docs/B2-docs/cli/harness-status/raw-20261210T135832Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 bin/freely:39 无条件打印 banner，stderr 捕获含 `  ▸ freely [dev]`，断言失败

### acceptance-2
- id: AT-002
- requirement: 非 --json 命令仍打印 dev banner（回归保护）
- acceptance_target: 人类 dev 提示能力不得被删除
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 真实子进程运行 bin/freely status --project <root>（不带 --json），断言 stderr 含 banner
- target_environment: fix/raw-20261210T135832Z-json-banner
- required_evidence: 断言 ok
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/harness-status/raw-20261210T135832Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-freely-json-banner-01.py
- expected_output: `[ok] non-json still prints banner`
- expected_RED_output: `[ok] non-json still prints banner`
- actual_RED_output: `[ok] non-json still prints banner`
- actual_output: `[ok] non-json still prints banner`
- evidence_file: docs/B2-docs/cli/harness-status/raw-20261210T135832Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 该断言基线即通过（回归保护项，非 bug 复现项）

## Unit
- acceptance_target: bin/freely banner 条件分支静态存在
- testing_layer: unit
- target_environment: fix/raw-20261210T135832Z-json-banner
- required_evidence: 测试脚本全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-freely-json-banner-01.py`。

## Integration
- acceptance_target: 子进程 stdout/stderr 分离语义
- testing_layer: integration
- target_environment: test-pre-merge-20261210T135832Z-json-banner
- required_evidence: 测试脚本全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-freely-json-banner-01.py`。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T135832Z-json-banner → develop merge chain
- required_evidence: guarded PR/merge 收据
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 以真实 bin/freely 子进程 + 真实 harness-status 命令验证 stdout/stderr 分离
1. 以 test 工位的执行日志作证据。
