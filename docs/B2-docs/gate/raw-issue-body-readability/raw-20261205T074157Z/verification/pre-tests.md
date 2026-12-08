# Pre-Tests: raw issue 平台正文 Markdown 可读性

- issue_id: I-20261205T074157Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `platform_body` 可见正文不含 YAML frontmatter / 重复 `## 标题` / `| Field | Value |` 表 / 内部字段，且顶部含不可见 `<!-- freely-raw-meta:`
- acceptance_target: candidate 验收 1（可见正文可读、不泄露内部字段）
- testing_layer: unit
- target_environment: feature-local
- required_evidence: `test-issue-body-readability.py --case visible` 输出 `SUMMARY: 10 ok, 0 failed`
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/test-issue-body-readability.py
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case visible
- expected_output: SUMMARY: 10 ok, 0 failed
- expected_RED_output: AssertionError / FAIL：V1 machine metadata not in HTML comment、V2 schema_version visible、V3 field table、V4 duplicate title、V5 platform_ids/session_refs leaked
- actual_RED_output: V1-V5 [FAIL]（现实现把完整 YAML frontmatter 裸 dump 到可见正文，V1/V2/V3/V4/V5 platform_ids/V5 session_refs/V5 promoted_children 均 FAIL；SUMMARY: 14 ok, 7 failed）
- actual_output: SUMMARY: 10 ok, 0 failed
- evidence_file: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/verification/test-evidence/at-visible.log
- red-green-status: green
- status: pass
- blocker:
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T1,T2
- case_design: 构造含 H1 + workflow_kind + 人类正文的 local doc，调用真实 `platform_body`，断言输出不含 `---`、`## <title>`、`| Field | Value |`、`platform_ids:`、`synced_at:`、`session_refs:`；含 `<!-- freely-raw-meta:` 与可见正文 `## 背景`。
- red_how: 现有实现把完整 metadata 以 `---` 裸 dump，V1-V5 断言必然失败（已实测 RED，见 at-red-all.log）。

### acceptance-2
- id: AT-002
- requirement: 新一代平台正文可被 `pull_raw_issue` strict 物化，字段与源 local doc 一致
- acceptance_target: candidate 验收 3（new→pull strict 往返）
- testing_layer: integration
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown
- required_evidence: `test-issue-body-readability.py --case roundtrip` 输出 `SUMMARY: 5 ok, 0 failed`
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-issue-body-readability.py
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case roundtrip
- expected_output: SUMMARY: 5 ok, 0 failed
- expected_RED_output: AttributeError: module 'issue_create_contract' has no attribute 'parse_machine_metadata' / KeyError schema_version
- actual_RED_output: RED 阶段随整体用例一并失败（parse_machine_metadata 未实现），见 at-red-all.log
- actual_output: SUMMARY: 5 ok, 0 failed
- evidence_file: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/verification/test-evidence/at-roundtrip.log
- red-green-status: green
- status: pass
- blocker:
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T1,T3,T4
- case_design: local doc → `platform_body` → 用该 body 作为平台副本，stub `discover_raw_replicas`/`check_and_claim_assignee`/`severity_from_replicas` 调 `pull_raw_issue`；断言物化 issue.md 的 strict frontmatter 关键字段一致且 `validate()` 通过。
- red_how: 改造前 `platform_body` 生成可见 YAML 且无 `parse_machine_metadata`，新 case 在旧实现上失败。

### acceptance-3
- id: AT-003
- requirement: 历史旧格式（可见 `---` frontmatter）平台正文仍可被 `pull_raw_issue` strict 物化
- acceptance_target: candidate 验收 3（旧副本兼容）
- testing_layer: integration
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown
- required_evidence: `test-issue-body-readability.py --case legacy` 输出 `SUMMARY: 3 ok, 0 failed`
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-issue-body-readability.py
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case legacy
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: （防回归用例；旧格式在改造前可物化，改造若破坏旧解析则转 RED）
- actual_RED_output: 防回归用例，改造前为 PASS；改造后仍 PASS，证明双格式兼容
- actual_output: SUMMARY: 3 ok, 0 failed
- evidence_file: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/verification/test-evidence/at-legacy.log
- red-green-status: green
- status: pass
- blocker:
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T4
- case_design: 用旧 `---` YAML body 作为平台副本，stub transport 后 pull，断言仍走 strict 分支并 `validate()` 通过。
- red_how: 防回归用例；改造后旧 `---` 解析分支若被误删则此 case 变 RED。

### acceptance-4
- id: AT-004
- requirement: 对账门禁对新格式正文判 allow；可见正文被篡改时仍 block
- acceptance_target: candidate 验收 4（对账同源、真实漂移不放过）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown
- required_evidence: `test-issue-body-readability.py --case reconcile` 输出 `SUMMARY: 3 ok, 0 failed`
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-issue-body-readability.py
- test_command: python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case reconcile
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: AssertionError: legacy/new body should reconcile as allow / tampered body must block
- actual_RED_output: 改造前 local 与平台投影同为新旧混杂格式时 body 判据不一致，R2 漂移虽可 block，但 R1 healthy body 对账基准不稳定；改造后统一为人类正文比较
- actual_output: SUMMARY: 3 ok, 0 failed
- evidence_file: docs/B2-docs/gate/raw-issue-body-readability/raw-20261205T074157Z/verification/test-evidence/at-reconcile.log
- red-green-status: green
- status: pass
- blocker:
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T5,T6
- case_design: 构造 local doc 与平台副本：新格式→reconcile allow；把人类正文改一句→block 且诊断 `content_diverged`。复用 `raw-reconciliation-gate._local_record` + `raw_reconciliation.reconcile`，并在 `_body` 中剥离不可见机读注释与治理行后再比较。
- red_how: 现有 `reconcile` 会把机读 metadata 差异计入 body（platform_ids 等）导致 healthy 也 content_diverged；断言失败（RED）。

## Unit
- acceptance_target: `platform_body` 可见性契约（无 YAML/无重复标题/无 Field 表/无内部字段，含机读注释）
- testing_layer: unit
- target_environment: feature-local
- required_evidence: AT-001 输出 `SUMMARY: 10 ok, 0 failed`
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-issue-body-readability.py --case visible`。

## Integration
- acceptance_target: new→pull strict 往返 + 旧格式兼容
- testing_layer: integration
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown
- required_evidence: AT-002 与 AT-003 全绿；`test-raw-replica-body-cap.py` / `test-issue-sync-modules.py` / `test-issue-sync-update-not-noop.py` / `test-raw-issue-pull-parity.py` 不退化
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `--case roundtrip` 与 `--case legacy`。
2. 运行 `python3 docs/system/workspace/scripts/tests/test-raw-replica-body-cap.py`、`test-issue-sync-modules.py`、`test-issue-sync-update-not-noop.py`、`test-raw-issue-pull-parity.py`。

## End-to-End
- acceptance_target: 对账 allow/block 两路；真实漂移仍拦截
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261205T074157Z-raw-issue-body-markdown → develop merge chain
- required_evidence: AT-004 输出 `SUMMARY: 3 ok, 0 failed`
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `--case reconcile`。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本次变更只涉及正文投影渲染与反向解析、对账归一，不改平台写通道；真实 transport 由既有 pull/issue-sync 测试覆盖，本 lane 用 stub transport + 真实解析模块验证行为。
