# Pre-Tests: scan 平台 issue 只按标题区分 [RAW-*]/[I-*]
- issue_id: I-20261209T104351Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: [RAW-*] 标题解析出 raw key
- acceptance_target: `platform_issue_raw_key("[RAW-20261209T023737Z] ...")` == 20261209T023737Z
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: 断言 [RAW-*] 标题返回对应 key。
- target_environment: feature worktree
- required_evidence: PASS 行
- evidence_level: mock
- artifact_ref: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-title-only-raw-key.py
- expected_output: PASS: [RAW-*] title yields raw key
- expected_RED_output: AttributeError: no attribute 'platform_issue_raw_key'
- actual_RED_output: 见 red.log（AttributeError）
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 先写测试；平台关联函数未实现 → RED

### acceptance-2
- id: AT-002
- requirement: [I-*] 标题返回 None（不归 raw）
- acceptance_target: `[I-20261209T080930Z-A] ...` 及其含 raw 引用的标题均返回 None
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: 两个 [I-*] 标题断言 None。
- target_environment: feature worktree
- required_evidence: 两条 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-title-only-raw-key.py
- expected_output: PASS: [I-*] title yields None / referencing raw- still None
- expected_RED_output: AttributeError
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 函数未实现 → RED

### acceptance-3
- id: AT-003
- requirement: 无前缀旧标题 title-only 回退 + 无 raw 引用返回 None
- acceptance_target: 旧标题含 raw-* 可解析；普通标题无 key
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: tasks.md#T1
- case_design: 断言 legacy 回退命中 + 普通标题 None。
- target_environment: feature worktree
- required_evidence: 两条 PASS
- evidence_level: mock
- artifact_ref: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-title-only-raw-key.py
- expected_output: PASS: legacy title fallback / title without any raw ref
- expected_RED_output: AttributeError
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 函数未实现 → RED

### acceptance-4
- id: AT-004
- requirement: `_build_raw_key_index` 排除 [I-*]、包含 [RAW-*]
- acceptance_target: 索引仅含 RAW 的 key，不含 I 的 key
- testing_layer: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: tasks.md#T2
- case_design: 构造含 [RAW-*] 与 [I-*] 的 platform_issues，断言索引含 raw key、不含 i key。
- target_environment: test-pre-merge-20261209T104351Z-scan-title-only-raw-key
- required_evidence: 两条 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/verification/test-evidence/green.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-title-only-raw-key.py
- expected_output: PASS: [RAW-*] indexed / PASS: [I-*] not indexed as a raw
- expected_RED_output: AttributeError（模块无函数）
- actual_RED_output: 见 red.log
- actual_output: PASS（见 green.log）
- evidence_file: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/verification/test-evidence/green.log
- red-green-status: green
- status: passed
- red_how: 函数未实现 → RED

## Unit
- acceptance_target: platform_issue_raw_key 前缀判定
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: test-scan-title-only-raw-key.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-001/002/003

## Integration
- acceptance_target: _build_raw_key_index 只索引 RAW
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: AT-004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. AT-004

## End-to-End
- acceptance_target: 真实平台 issue 列表中 [I-*] 不被当成 raw 候选
- testing_layer: end-to-end
- target_environment: test-pre-merge 工位（只读扫描）
- required_evidence: scan 输出无 [I-*] 产生的 raw 候选
- blocker_taxonomy: execution_pending_or_failed
1. 对真实 platform_issues 跑 `_build_raw_key_index` 断言无 I-* key

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 修复为纯身份判定逻辑，已在 feature/test lane 用真实模块导入与构造数据全绿；无可执行运行时边界需要额外真机验证。
