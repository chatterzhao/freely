# Pre-Tests — raw-20261205T142407Z

- issue_id: I-20261205T142407Z-A

## Acceptance Items

### acceptance-AT-101
- id: AT-101
- requirement: guarded merge 必须在 dry-run 与 staged tree 上 fail-closed 校验投影一致性
- acceptance_target: 缺少 helper/调用点时 RED；实现后 7 ok / 0 failed
- testing_layer: integration
- target_environment: fix-raw-20261205T142407Z-guarded-merge-projection-refresh
- required_evidence: `test-merge-gate-projections.py` 的 6 条断言
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/verification/test-evidence/AT-101.log
- test_command: python3 docs/system/workspace/scripts/tests/test-merge-gate-projections.py
- expected_output: SUMMARY: 7 ok, 0 failed
- expected_RED_output: helper/调用点缺失时 3 failed
- actual_RED_output: SUMMARY: 4 ok, 3 failed（AT-101-RED.log）
- actual_output: SUMMARY: 7 ok, 0 failed
- evidence_file: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/verification/test-evidence/AT-101-RED.log
- red-green-status: red-green
- status: passed
- red_how: 实现前 `pr-merge-guarded` 只调用 git merge，不调用 projection verifier
- task_refs: T2,T3,T4
- case_design: 读取 gate 源码并定位 dry-run 分支与 `git merge --continue` 前的调用点
- promotion_gate: RED→GREEN 同一套测试证据绑定 HEAD

### acceptance-AT-102
- id: AT-102
- requirement: 当前 develop 的投影漂移可被 record 修复
- acceptance_target: `freely projections verify` rc=0
- testing_layer: integration
- target_environment: fix-raw-20261205T142407Z-guarded-merge-projection-refresh
- required_evidence: `projections verify` 输出 67 projections consistent
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/verification/test-evidence/AT-102.log
- test_command: bash bin/freely projections record && bash bin/freely projections verify
- expected_output: [projections] ok (67 projections consistent)
- expected_RED_output: [projections] DRIFT in 2 projection(s)
- actual_RED_output: develop 1e1510960 复现 2 处漂移
- actual_output: [projections] ok (67 projections consistent)
- evidence_file: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/verification/test-evidence/AT-102.log
- red-green-status: green
- status: passed
- red_how: 084654Z 改真源未刷新锁
- task_refs: T3
- case_design: 对真实 worktree 运行 record/verify
- promotion_gate: verify rc=0

### acceptance-AT-201
- id: AT-201
- requirement: 全量 CI 无退化
- acceptance_target: `bin/test-all --ci` 全绿，新增回归在 CORE/CI_CORE
- testing_layer: integration
- target_environment: test-pre-merge-20261205T142407Z-guarded-merge-projection-refresh
- required_evidence: test-all SUMMARY 全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/verification/test-evidence/AT-201.log
- test_command: bash bin/test-all --ci
- expected_output: SUMMARY: 全绿
- expected_RED_output: 任一 CI_CORE 失败
- actual_RED_output: 084654Z 后基线 3 failed
- actual_output: pending
- evidence_file: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/verification/test-evidence/AT-201.log
- red-green-status: pending
- status: pending
- red_how: develop 基线漂移
- task_refs: T5
- case_design: 测试工位全量回归
- promotion_gate: test-gate LAST_TESTED_COMMIT 绑定最终 HEAD
