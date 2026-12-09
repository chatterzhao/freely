# Pre-Tests: 长路径安全 I/O
- issue_id: I-20261209T080853Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: Windows 长路径加扩展长度前缀，POSIX 透传
- acceptance_target: to_long_path 在 os.name=nt 且长度>260 时返回 `\?\` 前缀；POSIX 原样
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: mock os.name 断言前缀；POSIX 断言原样。
- target_environment: feature worktree
- required_evidence: 2 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-longpath-io-01.py
- expected_output: PASS: test_windows_prefix_on_long_path / test_posix_passthrough
- expected_RED_output: ModuleNotFoundError: longpath_io
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 新测试引用尚不存在的 helper → RED

### acceptance-2
- id: AT-002
- requirement: 共享封装对深层真实路径 exists/read/write 正确
- acceptance_target: 深层真实路径写入后 exists/is_file/read_text 均正确
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: tasks.md#T1
- case_design: 构造多层深层目录 + 长文件名，用 helper 写读。
- target_environment: test-pre-merge-20261209T080853Z-long-path-pathlib
- required_evidence: 1 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-longpath-io-01.py
- expected_output: PASS: test_deep_real_path_io
- expected_RED_output: ModuleNotFoundError
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: helper 不存在 → RED

### acceptance-3
- id: AT-003
- requirement: CP-008 门禁能识别直接 Path I/O 反模式
- acceptance_target: check_longpath_io 对直接 read_text 报错，对 safe_io 调用不报
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2
- case_design: 直接调用 gate 的检查函数，断言两条样本结果。
- target_environment: feature worktree
- required_evidence: 1 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-longpath-io-01.py
- expected_output: PASS: test_cp008_rule_detects_direct_io
- expected_RED_output: AttributeError: no attribute check_longpath_io
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 门禁规则不存在 → RED

### acceptance-4
- id: AT-004
- requirement: docs-migrate 用 helper，scan 对单文件 I/O 错误不崩溃/不静默跳过
- acceptance_target: docs-migrate.py 无直接 read_text/write_text/exists；scan 记录 io_error
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: tasks.md#T3
- case_design: 跑 cross-platform-gate（CP-008 覆盖 docs-migrate）rc=0；检查 scan 的 io_error 分支存在。
- target_environment: test-pre-merge-20261209T080853Z-long-path-pathlib
- required_evidence: gate rc=0 + 源码分支存在
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/quality/cross-platform-gate.py --project .
- expected_output: [cross-platform-gate] ok
- expected_RED_output: CP-008 findings on docs-migrate.py
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: docs-migrate 直接 I/O 触发 CP-008 → RED

## Unit
- acceptance_target: 前缀逻辑与 CP-008 定向检测
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- target_environment: feature worktree
- required_evidence: AT-001/003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001/003

## Integration
- acceptance_target: 深层真实路径 I/O 与 CP-008 全仓门禁
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- target_environment: test-pre-merge 工位
- required_evidence: AT-002/004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-002/004

## End-to-End
- acceptance_target: docs-migrate scan 在深层路径不崩溃、不漏检
- testing_layer: end_to_end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- target_environment: test-pre-merge 工位
- required_evidence: scan io_error 分支 + 真实深层路径用例通过
- blocker_taxonomy: execution_pending_or_failed
1. 执行 unit test test_deep_real_path_io 与 scan 检查

## Real-Environment
- real_environment_status: pass
- real_environment_reason: helper 与门禁用真实模块导入和真实深层路径验证；Windows 前缀逻辑用 os.name mock 覆盖。
