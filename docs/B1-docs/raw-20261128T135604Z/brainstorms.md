# B1 Brainstorms: raw-20261128T135604Z

## 0. 设计意图审计（先于方案）
- 诉求：pr-merge dry-run 对 dropped+docs-only closeout 仍用副本对账阻断。
- 时效：提出于 2026-11-28；2026-12-08 复核时 develop 已含等价实现。
- 覆盖者证据：raw-20261129T064402Z（feature/raw-20261129T064402Z-dropped-docs-only-lane），commit `198416156`「dropped docs-only closeout lane（统一判据，四命令放行）」，merge commit `5319ca614` 已在 develop。
  - `docs/system/workspace/scripts/worktree/worktree-common.sh:313` `freely_wt_raw_closeout_lane`（dropped 判据单一来源）
  - `docs/system/workspace/scripts/worktree/worktree-common.sh:328` `freely_wt_assert_raw_reconciled_readonly`（四命令继承 `--dropped-docs-only`）
  - `docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:75` `local_checks_enabled`（dropped-docs-only 跳过 local 维度）
- 本 raw 5 条期望（dropped+docs 放行 / dropped+code 仍拦 / absorbed 不变 / 复用 phase_gate 白名单 / H1 修复）全部由覆盖者实现。

## 收敛决策：dropped（诉求已被其它实现覆盖）
- 理由：前提「pr-merge 对 dropped docs-only 仍阻断」已不成立——develop 已实现并合入。
- 覆盖者：raw-20261129T064402Z / commit 198416156 / merge 5319ca614。
- 不重复实现；按 skill 要求 `freely comment` 留证据到双平台，再走 wt-close。
