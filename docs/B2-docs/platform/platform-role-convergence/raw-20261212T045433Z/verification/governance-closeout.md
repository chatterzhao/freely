# 治理收口（raw-20261212T045433Z）

- raw: raw-20261212T045433Z
- milestone: M-20261212T045433Z-A
- 说明: 本文件承载 **raw 级治理动作**（G1–G4）。它们不是某个 I-* 的能力实现切片，因此不放在
  `verification/tasks.md`（该文件只登记 owner 的执行分解，必须全部 `[x]` 才允许 `completed`）。
  G 项按顺序执行，执行后在此登记时间与证据。

## G1 B2 产物一致性自检

- 状态: 完成（2026-12-12T11:30Z）
- 证据: `verification/b2-consistency-selfcheck.md`
- 内容: I-* phase_state 双面一致、pre-tests 26 项（22 green + 4 not_applicable，0 pending/red，
  artifact_ref 无悬空）、tasks 40 项全绿、IDN 分工、六个门禁实测。

## G2 pr-create → pr-review → pr-merge

- pr-create-guarded: 完成 — gitee PR #450（`primary_platform: gitee`），Step 4/4 dry-run merge gate 通过
- pr-review-guarded: 完成 — `code-reviews/pr-review-raw-20261212T045433Z.md`，`verdict: pass`
  （ACP 不可用 → manual owner-lane 路径，L0 + 四层 + 四段门禁证据；自证风险已在该文档披露）
- pr-merge-guarded: 进行中 — 首次尝试被 issue-sync batch 阻断（develop 侧 `cmd-create` 仍硬编码
  github 建副本，与 adapter 的 intake 拒绝冲突），已按操作者动作补齐 4 个 intake 副本
  （gitee IL2C1N/IL2C1P/IL2C1Z/IL2C2L ↔ github #5516/#5517/#5518/#5519）；
  第二次尝试通过 issue-sync（5 个 issue 双平台 update/comment 均 success），在 governance 门禁处
  因 I-* 相位为 `in_verification` 被拒；已按 §governance 修正相位与任务结构后重试。
- 结论: 以最终 `develop` 上的合并回执为准（见本次合并提交的 `Freely-Merge-Path` 回执）。

## G3 13 条 absorbed 清单逐条 promote-finalize

- 状态: 待执行（合并完成后逐条 `freely issue-sync promote-finalize`）
- 清单: IL295O、IL296A、IL295Q、IL295S、IL295U、IL295Y、IL2965、IL2969、IL1YL4、IL292B、
  IL1ZCB、IL259A、IL28NH
- 约束: 不得提前、不得用 `wt-close --platform-only` 代替

## G4 wt-close 收口 dev + test 工位

- 状态: 待执行（`freely wt-close --raw-key 20261212T045433Z`）
- 约束: 必须在合并完成、G3 收口之后执行
