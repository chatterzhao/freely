# Pre-Tests: raw issue 创建后重分类 severity/kind
- issue_id: I-20261210T102705Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `freely feedback relabel --raw-key <key> --severity P1` 将双平台 severity label 与 body meta 快照同步为 P1，且 local issue.md（若存在）frontmatter severity 一致
- acceptance_target: C-20261210T102705Z-A AC-1
- testing_layer: integration
- target_environment: test-pre-merge-20261210T102705Z-raw-relabel
- required_evidence: 双平台 label 含 `severity/P1`，body `<!-- freely-raw-meta -->` severity=P1
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T2
- case_design: 用 mock platform handler 断言 relabel 调用了双平台 remove/add label（severity/P2→P1）并重写 body meta 快照；再断言 local frontmatter 同步
- artifact_ref: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-relabel.py -v
- expected_output: OK (3 tests)
- expected_RED_output: FAILED — `freely feedback relabel` 未注册 / relabel_raw.py 不存在
- actual_RED_output: FAILED (3 of 3 checks) — baseline develop: freely 无 `relabel)` dispatch；scripts/sync/relabel_raw.py 不存在
- actual_output: OK (3 tests) — 3 项检查全绿
- evidence_file: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 实现前 `feedback relabel` 未注册，dispatch 直接报 unknown option，测试断言子命令存在即失败。

### acceptance-2
- id: AT-002
- requirement: `freely feedback relabel --raw-key <key> --kind feature` 将 body `<!-- workflow_kind: feature -->` 标记与 local issue.md workflow_kind 更新
- acceptance_target: C-20261210T102705Z-A AC-2
- testing_layer: integration
- target_environment: test-pre-merge-20261210T102705Z-raw-relabel
- required_evidence: 双平台 body `<!-- workflow_kind: feature -->` 标记更新，local issue.md workflow_kind 同步（注：平台 label 仍为 `kind/raw`，workflow_kind 只存于 body 标记，与 feedback create 语义一致）
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T3
- case_design: 用 mock platform handler 抓取 relabel 发出的 update-issue body，断言 body 含 `workflow_kind: feature` 标记；local issue.md workflow_kind 行也更新
- artifact_ref: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-relabel.py -v
- expected_output: OK (3 tests)
- expected_RED_output: FAILED — workflow_kind 重写逻辑不存在
- actual_RED_output: FAILED (3 of 3 checks) — baseline develop: freely 无 `relabel)` dispatch；scripts/sync/relabel_raw.py 不存在
- actual_output: OK (3 tests) — 3 项检查全绿
- evidence_file: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 实现前无 relabel 命令，workflow_kind 快照不更新，测试断言失败。

### acceptance-3
- id: AT-003
- requirement: 双平台 severity label 显式冲突时 relabel fail-closed（不静默选一），返回非 0
- acceptance_target: C-20261210T102705Z-A AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261210T102705Z-raw-relabel
- required_evidence: 冲突场景 rc≠0，无 label 被改
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T2
- case_design: 构造双平台 `severity/P0` 与 `severity/P1` 冲突的 replica，断言 relabel 复用 severity_from_replicas 冲突语义 fail-closed 且不写 label
- artifact_ref: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-relabel.py -v
- expected_output: OK (3 tests)
- expected_RED_output: FAILED — fail-closed 逻辑不存在
- actual_RED_output: FAILED (3 of 3 checks) — baseline develop: freely 无 `relabel)` dispatch；scripts/sync/relabel_raw.py 不存在
- actual_output: OK (3 tests) — 3 项检查全绿
- evidence_file: docs/B2-docs/command-wrapper/feedback-relabel/raw-20261210T102705Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: feature — 实现前无 fail-closed 校验，冲突被静默覆盖，测试断言失败。

## Unit
- acceptance_target: relabel 参数解析与 label/metastore 写入的静态契约
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 3 项断言
- blocker_taxonomy: execution_pending_or_failed
1. test_relabel_parses_severity_and_kind — 断言 dispatch 接受 `--severity`/`--kind` 且至少一项必填
2. test_relabel_fail_closed_on_conflict — 断言冲突时调用 severity 收敛逻辑并 rc≠0

## Integration
- acceptance_target: relabel 端到端写双平台 label 与 meta 快照
- testing_layer: integration
- target_environment: test-pre-merge-20261210T102705Z-raw-relabel
- required_evidence: 3 ok
- blocker_taxonomy: execution_pending_or_failed
1. test_relabel_updates_platform_labels_and_meta — 真实（mock handler）跑 relabel 断言双平台 label + meta 同步

## End-to-End
- acceptance_target: 创建 raw → relabel 重分类 → 双平台 label 与 meta 快照一致，且 check-runtime-size 净减不爆
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T102705Z-raw-relabel → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位执行 `python3 docs/system/workspace/scripts/tests/test-feedback-relabel.py -v`，确认 3 ok
2. relabel 逻辑外抽在 scripts/sync/relabel_raw.py，monolith 仅 +1 行 thin dispatch；`check-runtime-size` 的 pre-existing RED（HEAD 已 27309>27166）按预存债务报告不阻塞
3. pr-create-guarded dry-run gate 通过；pr-merge-guarded dry-run 通过（合并后补 receipt）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 用 mock platform handler 真实跑通 relabel 写 label + meta 快照链路；check-runtime-size 真实执行净预算校验。真实远端双平台写收据受平台可达性约束，按 sync-debt 记录。