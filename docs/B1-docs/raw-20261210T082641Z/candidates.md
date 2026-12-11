---
candidate_id: C-20261210T082641Z-A
status: promoted
source_raw: raw-20261210T082641Z
created_at: 2026-12-11
milestone: M-20261210T082641Z-A
---

## C-20261210T082641Z-A: init --auto 先 materialize 模板再校验

- candidate_format_version: v2
- title: greenfield `freely init --auto` 先落地 PROJECT_INTENT/CONSTITUTION 模板再校验
- status: promoted
- design_verdict: bug（实现偏差）——存在性校验先于模板落地，greenfield 必失败
- anchor_refs:
  - `docs/B1-docs/raw-20260323T143500Z/candidates.md`「init 缺少空仓 bootstrap 统一语义」
  - `docs/system/workspace/scripts/runtime/freely:21237`「intent file not found」
  - `docs/system/workspace/scripts/runtime/freely:21652`「template_dir 复制循环」
  - `docs/B2-docs/runtime/init-runtime-sync/raw-20261208T160811Z/issues/I-20261208T160811Z-A.md`（init bootstrap followthrough）
- decision_reason: `--auto` 非交互入口在 greenfield 场景校验先于落地，导致 README 的初始化示例失败；外抽 materialize 逻辑到 bin/ 或 scripts/runtime/*.py 可同时满足 runtime 行数净减门禁。
- next_action: 进入 B2_IBM 物化 I-20261210T082641Z-A：prd + pre-tests（RED：--auto greenfield 失败）+ tasks + code-review；实现外抽到 `bin/`。
- revisit_trigger: 若 `--auto` 语义被其他 init issue（IL1WMJ/IL1WLQ）重定义，重新审视 scope。
- acceptance_criteria:
  - `freely init --auto`（greenfield，intent/constitution 指向尚不存在的 docs/ 路径）退出 0
  - `docs/PROJECT_INTENT.md` 与 `docs/CONSTITUTION.md` 由 `templates/*.md.template` 落地
  - 非 `--auto` 路径行为不变；已有文件仍按 skip/force 语义处理
  - `bin/check-runtime-size` 仍绿（freely 本体行数净减或不增）
- promotion_gate: B2 物化完整 + pre-tests RED 证据 + RED→dev→GREEN + 双平台无重复 issue
- open_questions: []
- acceptance_reviews:
  - reviewer: b1-self-review
  - mode: self
  - summary: B0 广搜确认无同 claim 重复；判定 bug；方案外抽符合行数门禁
  - verdict: pass
- promoted_issue_id: I-20261210T082641Z-A
- promoted_issue_path: docs/B2-docs/runtime/init-bootstrap-materialize/raw-20261210T082641Z/issues/I-20261210T082641Z-A.md
- milestone: M-20261210T082641Z-A
- session_refs: []
