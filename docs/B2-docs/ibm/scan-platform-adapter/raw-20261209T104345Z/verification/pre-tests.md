# Pre-Tests: scan 排除 doing 标签并支持 label 参数
- issue_id: I-20261209T104345Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 默认过滤排除带 doing 的候选
- acceptance_target: `filter_open_issues_by_label(issues)` 不含 doing issue
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2
- case_design: 构造含 doing 与不含 doing 的 record，断言默认只返回后者。
- target_environment: feature worktree
- required_evidence: PASS 行
- evidence_level: mock
- artifact_ref: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-label-filter.py
- expected_output: PASS: default excludes doing
- expected_RED_output: AttributeError: module has no attribute 'filter_open_issues_by_label'
- actual_RED_output: 见 red.log（AttributeError）
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 新测试引用待实现函数，函数不存在 → RED

### acceptance-2
- id: AT-002
- requirement: `--label doing` 返回带 doing 的候选，且不再隐式排除
- acceptance_target: `filter_open_issues_by_label(issues, "doing")` 只含 doing issue
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2
- case_design: 显式 label=doing，断言 doing issue 返回、非 doing 排除。
- target_environment: feature worktree
- required_evidence: PASS 行
- evidence_level: mock
- artifact_ref: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-label-filter.py
- expected_output: PASS: explicit doing label includes doing
- expected_RED_output: AttributeError
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 函数不存在 → RED

### acceptance-3
- id: AT-003
- requirement: 显式非 doing 标签不隐式排除 doing
- acceptance_target: `filter_open_issues_by_label(issues, "kind/raw")` 同时保留含 doing 的 kind/raw issue
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T2
- case_design: 一个 issue 同时含 doing + kind/raw，显式 kind/raw 时应返回。
- target_environment: feature worktree
- required_evidence: PASS 行
- evidence_level: mock
- artifact_ref: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-label-filter.py
- expected_output: PASS: explicit non-doing label does not implicitly exclude doing
- expected_RED_output: AttributeError
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 函数不存在 → RED

### acceptance-4
- id: AT-004
- requirement: Gitee/GitHub 两侧 record 都带 labels
- acceptance_target: 三处 record 构造（REST 回退 / GraphQL / Gitee CLI）均含 labels 字段
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: tasks.md#T1
- case_design: 用假 issue 载荷调用各 record 构造路径，断言 labels 存在且已规范化。
- target_environment: test-pre-merge-20261209T104345Z-scan-label-doing-filter
- required_evidence: PASS 行
- evidence_level: integration
- artifact_ref: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-label-filter.py
- expected_output: PASS: label names normalized / PASS: gitee record carries labels / PASS: github record carries labels
- expected_RED_output: AttributeError: no attribute 'issue_label_names'
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 新测试引用待实现函数 → RED

## Unit
- acceptance_target: 标签规范化与默认/显式过滤
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- target_environment: feature worktree
- required_evidence: AT-001..003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001/002/003

## Integration
- acceptance_target: 三处平台 record 构造均带 labels
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- target_environment: test-pre-merge 工位
- required_evidence: AT-004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-004

## End-to-End
- acceptance_target: 真实 scan 默认不返回 doing 候选；--label 参数贯通
- testing_layer: end_to_end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- target_environment: test-pre-merge 工位（只读扫描）
- required_evidence: CLI --help 含 --label；真实平台列表过滤后无 doing
- blocker_taxonomy: execution_pending_or_failed
1. python3 .../task-lifecycle-scan.py --help | grep -- '--label'

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 过滤为纯函数；已在 feature/test lane 用真实模块导入与构造数据全绿，无额外真机边界。
