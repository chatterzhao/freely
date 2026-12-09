---
candidate_id: C-20261209T084530Z-A
status: promoted
source_raw: raw-20261209T084530Z
created_at: 2026-12-09
milestone: M-20261209T084530Z-A
---

## C-20261209T084530Z-A: merge 锁陈旧持有者回收（跨平台存活判据）

- candidate_format_version: v2
- title: merge 锁陈旧持有者回收（跨平台存活判据）
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: docs/CROSS_PLATFORM_CONTRACT.md CP-004；docs/system/workspace/scripts/runtime/freely_lock.py:process_alive；docs/system/workspace/scripts/worktree/pr-merge-guarded:acquire_merge_lock
- decision_reason: 契约 CP-004 与权威 helper 已规定 MSYS pid 判活必须用 `ps -p`/`process_alive`；当前锁实现用裸 `kill -0`，导致死持有者被误判存活、回收分支不可达。按契约替换判据并补齐二次确认/审计即可修复，不需要改锁语义。
- next_action: B2 物化 I-20261209T084530Z-A（prd/pre-tests/tasks/IDN）→ dev 实现跨平台判活 + 陈旧锁回收 + 单测 → test → pr → merge
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - 持有者进程已死时，`pr-merge-guarded` 立即回收陈旧锁并继续，不再排队 300s
  - 持有者进程存活时，第二个 session 仍排队等待（既有语义不变）
  - 回收前二次确认（pid 文件未变 + `ps -p` 判死 + 锁 age/develop ref 证据）并写审计日志
  - 单测覆盖死持有者回收与 live 排队两条路径，且静态断言不依赖裸 `kill -0`
  - `CROSS_PLATFORM_CONTRACT.md` 补陈旧锁回收规则，实现引用不重复
- promotion_gate: 上述五条可由现有 `test-pr-merge-lock-queue` 扩展覆盖；不放宽 merge 互斥
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 根因（CP-004 判据未落地）确认；方案 A+C 只替换判活并补防御/审计，风险面限于锁生命周期
  - verdict: pass
- promoted_issue_id: I-20261209T084530Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261209T084530Z/issues/I-20261209T084530Z-A.md
- milestone: M-20261209T084530Z-A
- session_refs: []
