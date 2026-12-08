# Pre-Tests: GATE 1b 跨 raw 治理修复通道
- issue_id: I-20261204T120324Z-A
- related_issues: []

## Acceptance Items

### acceptance-AT-401
- id: AT-401
- requirement: 历史终态 dropped raw（platform_state: closed）被识别为跨 raw 治理修复
- acceptance_target: `cross_raw_governance_repair_reason` 返回非空理由
- testing_layer: unit
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: 测试断言 reason 非空且含 "cross-raw governance repair"
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-401.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py
- expected_output: SUMMARY: N ok, 0 failed
- expected_RED_output: 基线无该 helper，no-capability stub 返回 None，断言失败
- actual_RED_output: 以 GATE_SOURCE_ROOT 指向 test-pre-merge-20261204T120324Z-cross-raw-governance-repair（基线 1e1510960）运行取得
- actual_output: SUMMARY: 9 ok, 0 failed；AT-401..AT-406 全部通过（见 test-evidence/AT-GREEN.log）
- evidence_file: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-401.log
- red-green-status: green
- status: passed
- red_how: 基线 gate 不存在 cross_raw_governance_repair_reason，测试走 no-capability stub
- task_refs: T2,T3
- case_design: temp git repo 提交 dropped/closed 基线，写入仍终态的工作副本，调用 helper 断言非空

### acceptance-AT-402
- id: AT-402
- requirement: 历史终态 absorbed raw（platform_state: closed）同样被识别
- acceptance_target: absorbed 与 dropped 等价获得窄豁免
- testing_layer: unit
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: 测试断言 absorbed 基线返回非空理由
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-402.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py
- expected_output: SUMMARY: N ok, 0 failed
- expected_RED_output: 基线无 helper，断言失败
- actual_RED_output: 基线运行取得
- actual_output: SUMMARY: 9 ok, 0 failed；AT-401..AT-406 全部通过（见 test-evidence/AT-GREEN.log）
- evidence_file: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-402.log
- red-green-status: green
- status: passed
- red_how: 同 AT-401
- task_refs: T2,T3
- case_design: 基线设为 absorbed + closed，工作副本仍 absorbed，断言豁免

### acceptance-AT-403
- id: AT-403
- requirement: 活跃 raw（proposed + platform_state: open）不被豁免
- acceptance_target: 一工位一 raw 纪律不被放宽
- testing_layer: unit
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: 测试断言 reason is None
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-403.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py
- expected_output: SUMMARY: N ok, 0 failed
- expected_RED_output: stub 恒返回 None，该负例在基线即通过（不作为 RED 来源）
- actual_RED_output: 基线运行取得
- actual_output: SUMMARY: 9 ok, 0 failed；AT-401..AT-406 全部通过（见 test-evidence/AT-GREEN.log）
- evidence_file: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-403.log
- red-green-status: green
- status: passed
- red_how: 正向用例提供 RED，负例提供反向守卫
- task_refs: T2,T3
- case_design: 基线 proposed + open，断言不豁免

### acceptance-AT-404
- id: AT-404
- requirement: 终态 raw 被改回活跃态、或平台未关闭时不被豁免
- acceptance_target: 修复不得复活已关闭 raw
- testing_layer: unit
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: 两类负例均断言 reason is None
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-404.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py
- expected_output: SUMMARY: N ok, 0 failed
- expected_RED_output: 基线无 helper；该类负例在 GREEN 中必须保持不豁免
- actual_RED_output: 基线运行取得
- actual_output: SUMMARY: 9 ok, 0 failed；AT-401..AT-406 全部通过（见 test-evidence/AT-GREEN.log）
- evidence_file: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-404.log
- red-green-status: green
- status: passed
- red_how: 反向守卫：先写负例，防止实现放宽成「只看 phase」
- task_refs: T2,T3
- case_design: 基线 dropped+closed 但工作副本改 proposed；另一例基线 platform_state: open

### acceptance-AT-405
- id: AT-405
- requirement: 改动 promoted_children 不被豁免
- acceptance_target: 跨 raw 修复不得夹带新 I-*
- testing_layer: unit
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: 断言 reason is None
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-405.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py
- expected_output: SUMMARY: N ok, 0 failed
- expected_RED_output: 基线无 helper；负例在 GREEN 中必须保持
- actual_RED_output: 基线运行取得
- actual_output: SUMMARY: 9 ok, 0 failed；AT-401..AT-406 全部通过（见 test-evidence/AT-GREEN.log）
- evidence_file: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-405.log
- red-green-status: green
- status: passed
- red_how: 反向守卫
- task_refs: T2,T3
- case_design: 基线 dropped+closed，工作副本新增 promoted_children 条目

### acceptance-AT-406
- id: AT-406
- requirement: 豁免确实在 GATE 1b 块中接线
- acceptance_target: 防止 helper 只定义不被调用
- testing_layer: unit
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: 测试读取 gate 源码，断言 GATE 1b 块含 helper 调用与 warning 分支
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-406.log
- test_command: python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py
- expected_output: SUMMARY: N ok, 0 failed
- expected_RED_output: 基线源码无 helper 调用，断言失败
- actual_RED_output: 基线运行取得
- actual_output: SUMMARY: 9 ok, 0 failed；AT-401..AT-406 全部通过（见 test-evidence/AT-GREEN.log）
- evidence_file: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/verification/test-evidence/AT-406.log
- red-green-status: green
- status: passed
- red_how: 在测试内截取 GATE 1b 段源码做文本断言
- task_refs: T3
- case_design: 定位 `# ── GATE 1b` 到下一个 `# ──` 标记之间，断言含 `cross_raw_governance_repair_reason` 与 `warnings.append`

## Unit
- acceptance_target: helper 在终态/活跃/复活/平台/队列五种场景的判定
- testing_layer: unit
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: test-cross-raw-governance-repair.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-401..AT-405: `python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py`

## Integration
- acceptance_target: GATE 1b 接线
- testing_layer: integration
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: AT-406 源码接线断言通过
- blocker_taxonomy: execution_pending_or_failed
1. AT-406: `python3 docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py`

## End-to-End
- acceptance_target: 跨 raw 治理修复通道在真实 gate 中不破坏既有门禁
- testing_layer: end-to-end
- target_environment: fix-raw-20261204T120324Z-cross-raw-governance-repair
- required_evidence: 既有结构损坏豁免测试 13 ok / 0 failed；governance-only lane 测试 8 ok / 0 failed
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-governance-structural-repair-exemption.py` → SUMMARY: 13 ok, 0 failed
2. `python3 docs/system/workspace/scripts/tests/test-governance-only-lane.py` → SUMMARY: 8 ok, 0 failed
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 在真实工位以 Git Bash 执行 RED（基线工位）与 GREEN（本工位）两轮测试，并运行两项既有门禁回归测试，证据见 test-evidence/AT-*.log

