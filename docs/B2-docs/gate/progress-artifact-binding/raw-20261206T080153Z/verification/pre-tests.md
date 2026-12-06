# Pre-Tests: progress 路径单一契约

- issue_id: I-20261206T080153Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: gate 暴露单一可执行谓词，识别 canonical 与 legacy progress 路径，拒绝旧 epic 级泛化路径
- acceptance_target: raw 验收 3「skill 示例与 gate 正则一致」与验收 2「门禁强度不降低」
- testing_layer: unit
- target_environment: feature-local
- required_evidence: `test-progress-path-contract.py --case contract` 输出 `OK: contract`；canonical/legacy/旧路径三个断言均通过
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-progress-path-contract.py
- test_command: python3 docs/system/workspace/scripts/tests/test-progress-path-contract.py --case contract
- expected_output: OK: contract
- expected_RED_output: ImportError / AssertionError（is_progress_path 不存在或路径判定不符）
- actual_RED_output: AttributeError: module 'governance_merge_gate_contract' has no attribute 'is_progress_path'
- actual_output: (GREEN 阶段由 skill freely-test-execution 执行后填写)
- evidence_file: docs/B2-docs/gate/progress-artifact-binding/raw-20261206T080153Z/verification/test-evidence/red-at-001.log
- red-green-status: red
- status: pending
- blocker:
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T1,T4
- case_design: 直接从 gate 模块导入 is_progress_path，分别传入 canonical、legacy、旧 epic 级路径并断言布尔结果；不依赖平台或网络。
- red_how: 新增测试后首次执行，验证当前 gate 没有 is_progress_path 且旧实现无法识别 canonical 路径。

### acceptance-2
- id: AT-002
- requirement: dev-loop skill 的 progress 示例路径能被 gate 谓词直接识别
- acceptance_target: raw 验收 1「按 skill 指引创建的 progress 能直接通过 pr-create」与验收 3「测试钉住 skill 示例与 gate 一致」
- testing_layer: integration
- target_environment: test-pre-merge-20261206T080153Z-progress-path-gate-alignment
- required_evidence: `test-progress-path-contract.py --case skill` 输出 `OK: skill-aligned`
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-progress-path-contract.py
- test_command: python3 docs/system/workspace/scripts/tests/test-progress-path-contract.py --case skill
- expected_output: OK: skill-aligned
- expected_RED_output: AssertionError（skill 仍写 epic 级路径或 gate 不识别 canonical 示例）
- actual_RED_output: AssertionError: dev-loop skill must document the canonical issue-colocated progress path
- actual_output: (GREEN 阶段由 skill freely-test-execution 执行后填写)
- evidence_file: docs/B2-docs/gate/progress-artifact-binding/raw-20261206T080153Z/verification/test-evidence/red-at-002.log
- red-green-status: red
- status: pending
- blocker:
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T2,T4
- case_design: 从 SKILL.md 情景 B 抽取实际的 `docs/B2-docs/.../p-I-*.md` 示例路径，交给 gate 的 is_progress_path；文本与判据由同一函数绑定。
- red_how: 修改前 skill 示例为 epic 级路径，gate 谓词缺失；测试必然失败。

### acceptance-3
- id: AT-003
- requirement: canonical progress 绑定 owner 时 in_dev 实现变更通过门禁；无 owner 绑定时仍被拒绝，既有门禁回归不退化
- acceptance_target: raw 验收 2「绑定强度不降低」与验收 1「无需人工改路径」
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261206T080153Z-progress-path-gate-alignment
- required_evidence: `test-progress-gate-binding` 输出 OK；同一 git fixture 先验证 canonical bound 通过，再验证 unbound 被拒绝
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-progress-gate-binding
- test_command: bash docs/system/workspace/scripts/tests/test-progress-gate-binding
- expected_output: OK: progress gate binding
- expected_RED_output: [FAIL] canonical issue-colocated progress should satisfy the in_dev gate
- actual_RED_output: [FAIL] canonical issue-colocated progress should satisfy the in_dev gate；门禁仅输出两条 carries no same-line progress artifact
- actual_output: (GREEN 阶段由 skill freely-test-execution 执行后填写)
- evidence_file: docs/B2-docs/gate/progress-artifact-binding/raw-20261206T080153Z/verification/test-evidence/red-at-003.log
- red-green-status: red
- status: pending
- blocker:
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T1,T3,T4
- case_design: 在真实 git fixture 中构造 candidate→I-*→canonical progress→review 链，运行 governance-merge-gate --staged；随后移除 issue_id/issue_path，断言同一门禁拒绝。
- red_how: 新增用例在现有 gate 上会因 canonical 路径不在 progress_paths 而失败。

## Unit
- acceptance_target: `is_progress_path()` 对 canonical / legacy / 旧 epic 级路径的分类正确
- testing_layer: unit
- target_environment: feature-local
- required_evidence: AT-001 输出 OK: contract
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-progress-path-contract.py --case contract`。

## Integration
- acceptance_target: skill 示例路径与 gate 谓词一致；owner 绑定解析不被放宽
- testing_layer: integration
- target_environment: test-pre-merge-20261206T080153Z-progress-path-gate-alignment
- required_evidence: AT-002 输出 OK: skill-aligned；AT-003 全量门禁 PASS
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `--case skill` 对齐 skill 文本与 gate 谓词。
2. 运行 test-governance-merge-gate 全量回归。

## End-to-End
- acceptance_target: in_dev 实现变更按 skill 落 progress 后可通过 guarded promote，未绑定 owner 仍被拦
- testing_layer: end_to_end
- target_environment: test-pre-merge-20261206T080153Z-progress-path-gate-alignment → develop merge chain
- required_evidence: AT-003 的 git fixture 门禁结果 + pr-create-guarded 实际放行
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位跑 AT-003。
2. 在 dev 工位跑 pr-create-guarded，确认不再出现 no same-line progress 误拦。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本次变更只涉及 gate 判据、skill 文本与测试，不需要额外真实环境测试；真实 git fixture 已在 test-pre-merge 工位直接执行门禁。
