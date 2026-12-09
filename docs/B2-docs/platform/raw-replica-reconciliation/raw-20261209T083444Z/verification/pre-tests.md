# Pre-Tests: replica 副本跨状态发现 + 未登记副本诊断
- issue_id: I-20261209T083444Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 副本标题标识与匹配谓词正确（raw 与非 raw）
- acceptance_target: `replica_title_marker` / `match_raw_replica_title` 对 raw-* 与非 raw id 生成稳定标识并正确匹配
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: 断言 raw-20261209T023737Z → `[RAW-20261209T023737Z]`；非 raw id → `[<id>]`；匹配含标记标题为真、无关标题为假。
- target_environment: feature worktree
- required_evidence: 4 条断言 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-replica-discovery-unregistered.py
- expected_output: PASS: raw marker ... / PASS: match finds ... ; All replica discovery checks passed
- expected_RED_output: ImportError/AttributeError: No module named 'replica_registry'
- actual_RED_output: ModuleNotFoundError: No module named replica_registry（见 red.log）
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 先写测试引用 replica_registry；模块不存在 → ImportError → RED

### acceptance-2
- id: AT-002
- requirement: 未登记副本被诊断为 unregistered_replica
- acceptance_target: 配置平台副本 status=ok 但本地 platform_ids 缺失该平台 → 输出 unregistered_replica 诊断（含 observed_issue_id）
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2
- case_design: replicas={gitee ok IL1I5N, github ok 5175}，platform_ids 仅 github → 断言 1 条 gitee 诊断、code 正确、observed_issue_id=IL1I5N。
- target_environment: feature worktree
- required_evidence: AT-002 三条断言 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-replica-discovery-unregistered.py
- expected_output: PASS: unregistered gitee replica reported
- expected_RED_output: ImportError: replica_registry 未实现
- actual_RED_output: ModuleNotFoundError: No module named replica_registry（见 red.log）
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 同上，模块缺失即 RED

### acceptance-3
- id: AT-003
- requirement: 已登记/非 ok 副本不产生误诊
- acceptance_target: 两平台都登记 → 无诊断；副本 missing → 不算 unregistered
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2
- case_design: 断言已登记双平台无诊断；missing 副本不报 unregistered。
- target_environment: feature worktree
- required_evidence: 两条 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-replica-discovery-unregistered.py
- expected_output: PASS: both registered -> no diagnostic / PASS: missing replica is not 'unregistered'
- expected_RED_output: ImportError
- actual_RED_output: ModuleNotFoundError: No module named replica_registry（见 red.log）
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 同上

### acceptance-4
- id: AT-004
- requirement: 写侧副本发现跨状态 + 分页（不再 open-only）
- acceptance_target: `_gitee_find_by_local_id` 使用 `--state all` 且分页，不再 `--state open`
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T3
- case_design: 读取 lib-platform.sh 的 `_gitee_find_by_local_id` 片段，断言含 `--state all`、`--page`、`max_pages`，且不含 `--state open`。
- target_environment: feature worktree
- required_evidence: 三条静态断言 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-replica-discovery-unregistered.py
- expected_output: PASS: gitee discovery uses --state all / paginates / no longer open-only
- expected_RED_output: FAIL: gitee discovery no longer open-only（当前仍是 --state open）
- actual_RED_output: ModuleNotFoundError: No module named replica_registry（见 red.log）
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 当前实现为 --state open，静态断言直接 RED

### acceptance-5
- id: AT-005
- requirement: 门禁接线并 fail-closed
- acceptance_target: gate 导入并调用 `unregistered_replica_diagnostics`，命中时置 ok=False
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: tasks.md#T3,tasks.md#T4
- case_design: 断言 gate 源码导入 helper 且 fail-closed；并在 test-pre-merge 工位对 raw-20261209T023737Z 实跑 gate，确认输出 `unregistered_replica` 诊断。
- target_environment: test-pre-merge-20261209T083444Z-replica-labels-single-source
- required_evidence: 静态断言 PASS + 实跑 gate 诊断含 gitee unregistered_replica
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-replica-discovery-unregistered.py
- expected_output: PASS: gate imports unregistered helper / PASS: gate fails closed ...
- expected_RED_output: FAIL: gate imports unregistered helper
- actual_RED_output: ModuleNotFoundError: No module named replica_registry（见 red.log）
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261209T083444Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: gate 未接线前静态断言 RED；实跑 gate 无 unregistered 诊断

## Unit
- acceptance_target: replica_registry 纯函数 + 写侧静态契约
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: test-replica-discovery-unregistered.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 marker/match
2. AT-002 unregistered 诊断
3. AT-003 无误诊
4. AT-004 写侧跨状态分页

## Integration
- acceptance_target: gate 接线 fail-closed + 对真实 raw 产出 unregistered 诊断
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: gate 诊断含 gitee unregistered_replica
- blocker_taxonomy: execution_pending_or_failed
1. AT-005

## End-to-End
- acceptance_target: 修复后对 raw-20261209T023737Z 的 gitee 陈旧副本可被 update 发现（title 搜索命中 IL1I5N）
- testing_layer: end-to-end
- target_environment: test-pre-merge 工位（只读 list）
- required_evidence: 全状态搜索命中 IL1I5N
- blocker_taxonomy: execution_pending_or_failed
1. 全状态分页搜索冒烟

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 写侧修复已用真实 Gitee list API 冒烟验证（--state all 返回 100 条且命中已关闭副本 IL1I5N）；gate 对真实 raw 产出 unregistered 诊断。
- real_environment_explanation: 无额外 protected 环境缺口。
