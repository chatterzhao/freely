# Pre-Tests: raw issue 平台正文 Markdown 可读性

- issue_id: I-20261205T074157Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `platform_body` 可见正文不含 YAML frontmatter / 重复 `## 标题` / `| Field | Value |` 表 / 内部字段，且顶部含不可见 `<!-- freely-raw-meta:`
- acceptance_target: candidate 验收 1（可见正文可读、不泄露内部字段）
- testing_layer: unit
- target_environment: feature-local
- required_evidence: `test-issue-body-readability.py --case visible` 输出 `OK: visible`
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-issue-body-readability.py
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case visible
- expected_output: OK: visible
- expected_RED_output: AssertionError: visible body still dumps YAML frontmatter / duplicate title / field table
- actual_RED_output: (RED 阶段填写)
- actual_output: (GREEN 阶段填写)
- evidence_file: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/verification/test-evidence/at-001-visible.log
- red-green-status: pending
- status: pending
- blocker:
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T1,T2
- case_design: 构造含 H1 + workflow_kind + 人类正文的 local doc，调用真实 `platform_body`，断言输出不含 `---`、`## <title>`、`| Field | Value |`、`platform_ids:`、`synced_at:`、`session_refs:`；含 `<!-- freely-raw-meta:` 与可见正文 `## 背景`。
- red_how: 现有实现会把完整 metadata 以 `---` 裸 dump，断言必然失败（RED）。

### acceptance-2
- id: AT-002
- requirement: 新一代平台正文可被 `pull_raw_issue` strict 物化，字段与源 local doc 一致
- acceptance_target: candidate 验收 3（new→pull strict 往返）
- testing_layer: integration
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown
- required_evidence: `test-issue-body-readability.py --case roundtrip` 输出 `OK: roundtrip`
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-issue-body-readability.py
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case roundtrip
- expected_output: OK: roundtrip
- expected_RED_output: AttributeError: module 'issue_create_contract' has no attribute 'parse_machine_metadata' / KeyError schema_version
- actual_RED_output: (RED 阶段填写)
- actual_output: (GREEN 阶段填写)
- evidence_file: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/verification/test-evidence/at-002-roundtrip.log
- red-green-status: pending
- status: pending
- blocker:
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T1,T3,T4
- case_design: local doc → `platform_body` → 用该 body 作为平台副本，stub `discover_raw_replicas`/`check_and_claim_assignee`/`severity_from_replicas` 调 `pull_raw_issue`；断言物化 issue.md 的 strict frontmatter 关键字段（schema_version/local_id/kind/created_at）与原 doc 一致且 `validate()` 通过。
- red_how: 现有 `platform_body` 生成可见 YAML；改造后新注释解析缺失 → 新 case 在旧实现上失败。

### acceptance-3
- id: AT-003
- requirement: 历史旧格式（可见 `---` frontmatter）平台正文仍可被 `pull_raw_issue` strict 物化
- acceptance_target: candidate 验收 3（旧副本兼容）
- testing_layer: integration
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown
- required_evidence: `test-issue-body-readability.py --case legacy` 输出 `OK: legacy`
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-issue-body-readability.py
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case legacy
- expected_output: OK: legacy
- expected_RED_output: (该 case 在旧实现上应 PASS——用于防回归；若改造破坏旧解析则转 RED)
- actual_RED_output: (RED 阶段填写)
- actual_output: (GREEN 阶段填写)
- evidence_file: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/verification/test-evidence/at-003-legacy.log
- red-green-status: pending
- status: pending
- blocker:
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T4
- case_design: 用旧 `---` YAML body（现 `platform_body` 产物）作为平台副本，stub transport 后 pull，断言仍走 strict 分支并 `validate()` 通过，证明双格式兼容。
- red_how: 防回归用例；改造后若旧 `---` 解析分支被误删则此 case 变 RED。

### acceptance-4
- id: AT-004
- requirement: 对账门禁对新旧两代平台正文判 allow；可见正文被篡改时仍 block
- acceptance_target: candidate 验收 4（对账兼容且不降低强度）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown
- required_evidence: `test-issue-body-readability.py --case reconcile` 输出 `OK: reconcile`
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-issue-body-readability.py
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case reconcile
- expected_output: OK: reconcile
- expected_RED_output: AssertionError: legacy platform body should reconcile as allow / tampered body must block
- actual_RED_output: (RED 阶段填写)
- actual_output: (GREEN 阶段填写)
- evidence_file: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/verification/test-evidence/at-004-reconcile.log
- red-green-status: pending
- status: pending
- blocker:
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T5,T6
- case_design: 构造 local doc 与平台副本：新格式→reconcile allow；旧格式（归一后等价）→allow；把人类正文改一句→block。复用 `raw-reconciliation-gate._local_record` + `raw_reconciliation.reconcile`。
- red_how: 现有 `reconcile` 对旧格式平台正文与新投影会报 content_diverged（缺归一化）→ 断言失败（RED）。

## Unit
- acceptance_target: `platform_body` 可见性契约（无 YAML/无重复标题/无 Field 表/无内部字段，含机读注释）
- testing_layer: unit
- target_environment: feature-local
- required_evidence: AT-001 输出 `OK: visible`
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case visible`。

## Integration
- acceptance_target: new→pull strict 往返 + 旧格式兼容
- testing_layer: integration
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown
- required_evidence: AT-002 `OK: roundtrip`；AT-003 `OK: legacy`；`test-raw-replica-body-cap.py` / `test-issue-sync-modules.py` 不退化
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `--case roundtrip` 与 `--case legacy`。
2. 运行 `python3 docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py` 与 `python3 docs/system/workspace/scripts/tests/test-issue-sync-modules.py`。

## End-to-End
- acceptance_target: 对账 allow/block 两路；真实漂移仍拦截
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown → develop merge chain
- required_evidence: AT-004 `OK: reconcile`
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `--case reconcile`。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本次变更只涉及正文投影渲染与反向解析、对账归一，不改平台写通道；真实 transport 已由既有 pull/issue-sync 测试覆盖，本 lane 用 stub transport + 真实解析模块验证行为。
