# Pre-Tests: scan 按父 RAW 状态过滤在研 I-* 假任务
- issue_id: I-20261210T124043Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `linked_parent_raw_key` 从 promoted_from / source_raw / I-* 名称解析父 raw key
- acceptance_target: raw 验收「先由 I-{raw_key}-A 或 source_raw 推导父 raw_key」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: A1,A2
- case_design: 构造三个 linked dict（promoted_from / source_raw / 仅 name=I-20261211T010203Z-A），断言分别返回 raw-...；无关系者返回空串
- target_environment: fix-raw-20261210T124043Z-scan-i-parent-state（feature-local）
- required_evidence: 全部断言 exit 0
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/unit/test-task-lifecycle-scan-parent-state.py
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-task-lifecycle-scan-parent-state.py
- expected_output: `all parent-resolution assertions passed`，exit 0
- expected_RED_output: ImportError / AttributeError（函数不存在），exit 1
- actual_RED_output: `AttributeError: module 'tscan_parent_unit' has no attribute 'linked_parent_raw_key'`（见 test-evidence/acceptance-1-red.log）
- actual_output: `all parent-resolution assertions passed`（见 test-evidence/acceptance-1-green.log）
- evidence_file: docs/B2-docs/runtime/scan/raw-20261210T124043Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 在修复前运行，新函数尚未存在，导入失败

### acceptance-2
- id: AT-002
- requirement: I-* 在父 RAW absorbed / 非终态 / 有 worktree / 关系未知时跳过，父 dropped 且无在研子项时仍上报
- acceptance_target: raw 验收「假任务消除且真错位不漏」
- testing_layer: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A3,A4
- case_design: 以受控 fixture 调 scan()，断言父 absorbed 的 in_dev I-* 不在 items；父 dropped 且无 worktree 的非终态 I-* 仍在 items 且 subcategory=2a_non_terminal
- target_environment: test-pre-merge-20261210T124043Z-scan-i-parent-state（premerge-integration）
- required_evidence: 扫描断言全部 exit 0
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-freely-task-source-scan-parent-state.py
- test_command: python3 docs/system/workspace/scripts/tests/test-freely-task-source-scan-parent-state.py
- expected_output: `all parent-state scan assertions passed`，exit 0
- expected_RED_output: 父 absorbed 的 I-* 仍出现在 items，AssertionError
- actual_RED_output: `AssertionError: in-progress I-* with absorbed parent must be skipped`（见 test-evidence/acceptance-2-red.log）
- actual_output: `all parent-state scan assertions passed`（见 test-evidence/acceptance-2-green.log）
- evidence_file: docs/B2-docs/runtime/scan/raw-20261210T124043Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 修复前运行，原循环不查父状态，假任务仍在

## Unit
- acceptance_target: linked_parent_raw_key 从 promoted_from / source_raw / I-* 名称解析父 RAW key
- testing_layer: unit
- target_environment: fix-raw-20261210T124043Z-scan-i-parent-state（feature-local）
- required_evidence: AT-001 GREEN（all parent-resolution assertions passed）
- blocker_taxonomy: execution_pending_or_failed
- replacement_evidence: test-evidence/acceptance-1-green.log
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-task-lifecycle-scan-parent-state.py`，断言三种父 key 来源解析为裸 key、无关系返回空串。

## Integration
- acceptance_target: scan 对父 absorbed 的在研 I-* 跳过、父 dropped 的真错位仍上报
- testing_layer: integration
- target_environment: test-pre-merge-20261210T124043Z-scan-i-parent-state（premerge-integration）
- required_evidence: AT-002 GREEN（all parent-state scan assertions passed）
- blocker_taxonomy: execution_pending_or_failed
- replacement_evidence: test-evidence/acceptance-2-green.log
1. 运行 `python3 docs/system/workspace/scripts/tests/test-freely-task-source-scan-parent-state.py`，断言父 absorbed 的 in_dev I-* 被跳过、父 dropped 的非终态 I-* 仍上报。

## End-to-End
- acceptance_target: 真实项目 scan 的 i_non_terminal 假任务消失
- testing_layer: end-to-end
- target_environment: /Users/zhaoyu/Downloads/code/my-freely/freely（真实 develop）
- required_evidence: task-lifecycle-scan.py --json 的 Counter 中 i_non_terminal=0
- blocker_taxonomy: execution_pending_or_failed
- replacement_evidence: test-evidence/acceptance-2-green.log（真实项目复验）
1. 在真实项目运行 `python3 docs/system/workspace/scripts/runtime/task-lifecycle-scan.py --project <root> --json` 并统计 station，断言 `i_non_terminal` 假任务为 0。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 在 test-pre-merge 工位执行 `freely test-gate run` 真跑 4 项测试（rc=0, status=completed, evidence=.freely/run/test-evidence.log）；并在真实项目上对当前代码运行 `task-lifecycle-scan.py --json`，Counter 从含 `i_non_terminal=1`（I-20261207T072749Z-A 假任务）变为 `i_non_terminal=0`，证明修复在真实环境生效，而非仅夹具通过。
- real_environment_command: python3 docs/system/workspace/scripts/runtime/task-lifecycle-scan.py --project /Users/zhaoyu/Downloads/code/my-freely/freely --json
- real_environment_evidence: `.freely/run/test-evidence.log` 在 test-pre-merge 工位；真实 scan 输出见 AT-002 的 GREEN 记录
