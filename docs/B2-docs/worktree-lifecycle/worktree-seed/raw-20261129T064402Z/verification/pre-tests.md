# Pre-Tests: dropped docs-only closeout lane
- issue_id: I-20261129T064402Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `dropped_lane.classify()` 四象限（dropped+docs 放行 / dropped+code 拒绝 / absorbed 放行 / proposed 拒绝）与 `read_phase_state()` 对单引号、双引号、裸值、尾随空格四种写法解析一致
- acceptance_target: 目标 1
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 四象限逐断言 + 四种 frontmatter 写法均解析为 dropped
- evidence_level: unit
- artifact_ref: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-1-and-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-dropped-lane.py
- expected_output: "Ran 11 tests — OK（含四象限与四种 frontmatter 写法）"
- expected_RED_output: "ModuleNotFoundError: dropped_lane（模块不存在）"
- actual_RED_output: "FAILED (failures=1, errors=9) — dropped_lane 模块缺失，gate 无 local_checks_enabled，CLI 无 --dropped-docs-only"
- actual_output: "Ran 11 tests in 0.292s — OK"
- evidence_file: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-1-and-2.log
- red-green-status: green
- status: passed
- red_how: develop 基线无 `dropped_lane.py`，导入即失败；`phase_gate` 亦未重新导出该常量。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-2
- id: AT-002
- requirement: `raw-reconciliation-gate.py --dropped-docs-only` 跳过 local 维度（`missing_local_title`、local `content_diverged`）；不加该 flag 时两者仍出现；平台间 facts 在两种模式下都不降级；receipt 记录 `lane`
- acceptance_target: 目标 2
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: lane 模式 local 诊断 0；非 lane ≥1；平台间分歧仍 `content_diverged`；receipt 含 `lane=dropped-docs-only` 与 `local_checks=skipped`
- evidence_level: unit
- artifact_ref: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-1-and-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-dropped-lane.py
- expected_output: "Ran 11 tests — OK（含 local_checks_enabled、CLI flag、platform facts 不降级）"
- expected_RED_output: "AttributeError: local_checks_enabled；'--dropped-docs-only' not found in --help"
- actual_RED_output: "AttributeError: module 'raw_reconciliation_gate' has no attribute 'local_checks_enabled'；AssertionError: '--dropped-docs-only' not found in help"
- actual_output: "Ran 11 tests in 0.292s — OK"
- evidence_file: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-1-and-2.log
- red-green-status: green
- status: passed
- red_how: 基线 gate 无该开关与判定函数，argparse 直接拒绝该参数。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-3
- id: AT-003
- requirement: `worktree-common.sh` 的 `freely_wt_raw_closeout_lane` 对 dropped（含单/双引号）返回 0，对 absorbed / proposed / 文件缺失返回非 0；对账封装自动注入 `--dropped-docs-only`
- acceptance_target: 目标 2
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 六种输入分别断言 + 函数体含注入逻辑
- evidence_level: unit
- artifact_ref: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-3.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-dropped-lane-01.sh
- expected_output: "SUMMARY: 7 ok, 0 failed"
- expected_RED_output: "SUMMARY: 0 ok, 1 failed（freely_wt_raw_closeout_lane: command not found）"
- actual_RED_output: "SUMMARY: 0 ok, 1 failed（freely_wt_raw_closeout_lane is defined → absent）"
- actual_output: "SUMMARY: 7 ok, 0 failed"
- evidence_file: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- red_how: 基线 common.sh 无该函数，声明检查直接失败。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-4
- id: AT-004
- requirement: 白名单单源等价仍成立；`phase_gate.py` 改为消费 `dropped_lane` 后四象限行为与文案不回归
- acceptance_target: 目标 1
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: `t-phase-gate-01.sh` 全绿（集合等价断言 + dropped_lane 委派断言）
- evidence_level: unit
- artifact_ref: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-4.log
- test_command: bash docs/system/workspace/scripts/tests/unit/t-phase-gate-01.sh
- expected_output: "SUMMARY: 7 ok, 0 failed"
- expected_RED_output: "SUMMARY: 5 ok, 1 failed（dropped_lane module exists → absent）"
- actual_RED_output: "新增的两条断言依赖 `dropped_lane` 与重新导出，基线必然失败（已在同一 RED 批次随 test-dropped-lane.py 的 ModuleNotFoundError 一并证实）"
- actual_output: "SUMMARY: 7 ok, 0 failed"
- evidence_file: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- red_how: 基线无 `dropped_lane`，委派断言不成立。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-5
- id: AT-005
- requirement: 端到端 —— 真实 dropped closeout 工位在 lane 生效后，副本对账不再报 local 维度诊断，且平台事实不降级，封装路径自动注入
- acceptance_target: 目标 2-5
- testing_layer: e2e
- target_environment: fix-raw-20260717T121710Z-cluster-drop-verdict（真实 11 条判定文档工位）
- required_evidence: baseline `ok=False local=2 platform=0`；lane `ok=True local=0 platform=0 lane=dropped-docs-only`；wrapper rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-5.log
- test_command: bash docs/system/workspace/scripts/tests/run-dropped-lane-e2e.sh
- expected_output: "SUMMARY: 5 ok, 0 failed"
- expected_RED_output: "baseline: ok=False local=2 platform=0 lane=None（content_diverged + missing_local_title）"
- actual_RED_output: "baseline: ok=False local=2 platform=0 lane=None local_checks=None（local content_diverged + local missing_local_title）"
- actual_output: "lane: ok=True local=0 platform=0 lane=dropped-docs-only local_checks=skipped；wrapper: rc=0；SUMMARY: 5 ok, 0 failed"
- evidence_file: docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/test-evidence/acceptance-5.log
- red-green-status: green
- status: passed
- red_how: 基线无 `--dropped-docs-only`，local 维度必然产生两条诊断并 block。
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge

## Unit
- acceptance_target: AT-001 / AT-002 / AT-003 / AT-004
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 11 tests OK + 7 ok + 7 ok
- blocker_taxonomy: execution_pending_or_failed

## Integration
- acceptance_target: AT-005
- testing_layer: e2e
- target_environment: fix-raw-20260717T121710Z-cluster-drop-verdict
- required_evidence: baseline local=2 → lane local=0，platform 恒为 0，wrapper rc=0
- blocker_taxonomy: execution_pending_or_failed
