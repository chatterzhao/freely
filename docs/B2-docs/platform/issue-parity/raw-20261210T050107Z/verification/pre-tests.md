# Pre-Tests: linked I-* 平台标题格式统一

- issue_id: I-20261210T050107Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 新建 linked I-* 的平台标题严格为 `[I-*]: <纯标题>`，无内层 ID 重复
- acceptance_target: raw-20261210T050107Z 验收「新建 linked I-* 的平台标题严格为 `[I-*]: <纯标题>`；不存在 `[I-*] I-*:` 形式」
- testing_layer: integration
- target_environment: test-pre-merge-20261210T050107Z-b1
- required_evidence: 进程级测试输出显示 `platform_title()` 对 linked 输入返回 `[lid]: 纯标题`，对带内层 ID 的输入剥离后仍返回同格式；scaffold 产物含 issue_title
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-1.log
- test_command: cd <project> && python3 docs/system/workspace/scripts/tests/test-linked-platform-title.py > docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-1.log 2>&1
- expected_output: Ran N tests ... OK；test_platform_title_linked_uses_colon / test_platform_title_strips_inner_id / test_scaffold_linked_declares_issue_title 全部 ok
- expected_RED_output: AssertionError: expected '[I-20260101T000000Z-A]: 纯标题' but got '[I-20260101T000000Z-A] 纯标题'（证明 bug 可复现）
- actual_RED_output: AssertionError: linked title uses colon and no inner ID (got '[I-20260101T000000Z-A] plain title')；scaffold issue_title 缺失；SUMMARY: 1 ok, 3 failed（bug 可复现）
- actual_output: SUMMARY: 4 ok, 0 failed；test_platform_title_linked_colon / test_platform_title_strips_inner_id / test_platform_title_raw_unchanged / test_scaffold_linked_declares_issue_title 全部 ok
- evidence_file: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A4
- case_design: 直接调用共享契约 `platform_title()` 与 `scaffold_linked()`（纯函数/字符串生成，无平台 I/O），断言新格式与历史兼容剥离
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: fix——在修复前对当前 `platform_title()` 输入 linked 标题，实得 `[lid] I-*: title`（无冒号、双 ID），与新期望不符，bug 可复现。

### acceptance-2
- id: AT-002
- requirement: 变更通过跨平台门禁（shell 兼容、路径、UTF-8、锁/进程）
- acceptance_target: docs/CROSS_PLATFORM_CONTRACT.md CP-001~006
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: freely check-cross-platform 退出码 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-2.log
- test_command: cd <project> && bin/freely check-cross-platform --project <project> > docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-2.log 2>&1
- expected_output: 退出码 0，无 CP-001~006 违规
- expected_RED_output: 若引入 bash 反模式或跨平台不兼容写法则报违规
- actual_RED_output: 静态门禁，RED 阶段尚无变更，不适用
- actual_output: [cross-platform-gate] ok: no known cross-platform anti-pattern found（退出码 0）
- evidence_file: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 静态门禁，修复前因缺少变更不适用；修复后在 dev/test 工位执行，确认未引入反模式。

### acceptance-3
- id: AT-003
- requirement: 相关既有测试 fixture 更新为新格式后全部通过，无回归
- acceptance_target: raw-20261210T050107Z「scaffold / 标题投影测试覆盖该格式并全部通过」
- testing_layer: integration
- target_environment: test-pre-merge-20261210T050107Z-b1
- required_evidence: test-raw-title-normalize.py 与 t-raw-title-normalize-01.sh 通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-3.log
- test_command: cd <project> && python3 docs/system/workspace/scripts/tests/test-raw-title-normalize.py > docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-3.log 2>&1
- expected_output: SUMMARY: N ok, 0 failed；退出码 0
- expected_RED_output: 修复前 fixture 为旧格式，更新后若投影契约未改则测试仍过（回归保护），断言新格式断言在 AT-001
- actual_RED_output: 与 AT-001 同源，作为回归保护
- actual_output: SUMMARY: 20 ok, 0 failed；test-link-issue fixture 更新后无回归
- evidence_file: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: pass
- blocker:
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:
- red_how: 回归保护；旧行为在修复前已成立，更新 fixture 后确认不回归。

## Unit

- acceptance_target: platform_title 各分支（raw 不变 / linked 冒号 / 历史剥离）与 scaffold issue_title 字段
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 的进程级测试覆盖三个断言
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-linked-platform-title.py` — 验证 platform_title 的 raw/linked/剥离分支与 scaffold 字段（AT-001）。
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## Integration

- acceptance_target: 共享契约在 issue-sync 投影路径中的真实输出
- testing_layer: integration
- target_environment: test-pre-merge-20261210T050107Z-b1
- required_evidence: AT-001 + AT-003 证据；确认 lib-content.sh 的 `_platform_title` 仍调用同一契约函数
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely test-lane premerge-integration -- python3 docs/system/workspace/scripts/tests/test-linked-platform-title.py` — 在 test-pre-merge 工位验证（AT-001）。
2. `grep -n 'platform_title' bin/issue-sync.d/lib-content.sh` — 确认投影入口未改（AT-003）。

## End-to-End

- acceptance_target: 新建 linked I-* 的真实平台标题严格符合 `[I-*]: <纯标题>`
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T050107Z-b1 → develop merge chain
- required_evidence: pr-create-guarded / pr-merge-guarded 门禁回执
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely check-cross-platform --project <project>` — 跨平台门禁（AT-002）。
2. `./bin/freely pr-create-guarded` → `./bin/freely pr-merge-guarded develop <branch>` — 受控 PR 与合并回执，验证新契约随流程落地。

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 由本轮 wt-create 创建工位并在 test-pre-merge 工位以真实共享契约执行 RED→GREEN；pr-create/pr-merge 用真实流程验证。
