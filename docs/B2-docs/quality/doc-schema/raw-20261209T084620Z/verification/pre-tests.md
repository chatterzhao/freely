# Pre-Tests: doc_schema 解析 YAML 块序列
- issue_id: I-20261209T084620Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 4 个块序列键解析为精确列表
- acceptance_target: required_sections / adequacy_required_fields / adequacy_hint_fields / not_applicable_reasons 均为 list 且内容正确
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: 断言 4 个键的精确列表值。
- target_environment: feature worktree
- required_evidence: 3 个 unittest PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-doc-schema-block-seq-01.py
- expected_output: PASS: test_block_sequence_keys_are_lists
- expected_RED_output: AssertionError: '' != ['surface_kind', 'target_lane', 'promotion_gate']
- actual_RED_output: 见 red.log（断言失败，实际值 ''）
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 新测试断言块序列键为列表，基线返回 '' → RED

### acceptance-2
- id: AT-002
- requirement: 行内数组键解析结果不变
- acceptance_target: surface_kinds / target_lanes / red_green_statuses 仍为原列表
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: 断言行内数组键包含原值。
- target_environment: feature worktree
- required_evidence: PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-doc-schema-block-seq-01.py
- expected_output: PASS: test_inline_arrays_unchanged
- expected_RED_output: (基线本项可能通过；RED 由 AT-001 证明)
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 同一测试文件，基线 AT-001 失败即整文件 RED

### acceptance-3
- id: AT-003
- requirement: 原 4 个契约用例不回归
- acceptance_target: test-doc-schema.py 4 用例全通过，并新增块序列断言
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2
- case_design: 子进程跑 test-doc-schema.py 并断言 rc=0；新增块序列用例。
- target_environment: feature worktree
- required_evidence: PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-doc-schema-block-seq-01.py
- expected_output: PASS: test_existing_contract_tests_still_pass
- expected_RED_output: (由 AT-001 提供 RED)
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 基线新增用例失败 → RED

### acceptance-4
- id: AT-004
- requirement: pretests-gate adequacy 判定恢复（有字段→0，无字段→evidence_plan_missing）
- acceptance_target: 对含 surface_kind 等 v2 字段且证据齐备的 pre-tests 返回 0；对不含字段的仍报 evidence_plan_missing
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: tasks.md#T3
- case_design: 用本 issue 的 pre-tests（含 v2 字段 + 证据）跑 bin/pretests-gate --require-adequacy，断言 rc=0；用无 v2 字段的最小样本断言 rc!=0 且输出 evidence_plan_missing。
- target_environment: test-pre-merge-20261209T084620Z-doc-schema-yaml-block-seq
- required_evidence: 两条 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-doc-schema-block-seq-01.py
- expected_output: PASS: adequacy fields derived from schema (non-empty tuple)
- expected_RED_output: ADEQUACY_REQUIRED_FIELDS == () → 恒 evidence_plan_missing
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 原子集为空使门禁恒失败 → RED；修复后字段集恢复

## Unit
- acceptance_target: load_schema 块序列与行内数组
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- target_environment: feature worktree
- required_evidence: AT-001..003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001/002/003

## Integration
- acceptance_target: pretests-gate 从 schema 派生 adequacy 字段并正确判定
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- target_environment: test-pre-merge 工位
- required_evidence: AT-004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-004

## End-to-End
- acceptance_target: test-pre-merge → develop 受保护晋级不再被恒失败阻断
- testing_layer: end_to_end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- target_environment: test-pre-merge 工位（只读验证）
- required_evidence: doc_schema 字段非空 + 既有 pre-tests 门禁 rc=0
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位执行 AT-004 命令

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 解析器为纯函数；已在 feature/test lane 用真实模块导入与真实 schema 全绿。
