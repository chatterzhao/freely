---
candidate_id: C-20261210T120211Z-A
status: promoted
source_raw: raw-20261210T120211Z
created_at: 2026-12-10
milestone: M-20261210T120211Z-A
---

## C-20261210T120211Z-A: PROJECT_ROOT 迁移后受控自愈

- candidate_format_version: v2
- title: PROJECT_ROOT 指向失效目录时从 --project/git 根自愈 config 并留审计
- status: promoted
- design_verdict: bug（与 brainstorms.md §0 判定一致）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely:4518-4530（`load_config` 的 PROJECT_ROOT 存在性校验，当前硬失败）
  - docs/system/workspace/scripts/runtime/freely_config.py:191（`upsert` 单一配置写入通道）
- decision_reason: `load_config` 已经拿到解析后的 `--project` 真源，但没有在 PROJECT_ROOT 失效时利用它；修复点在校验前置一个受控自愈步骤，复用既有 upsert 写入通道与审计目录，改动最小且根因收敛。
- next_action: B2 物化 I-* 与 pre-tests；dev 新增 repair helper + 接入 `load_config`；RED→GREEN。
- revisit_trigger: 若自愈把 config 改到错误目录，或健康配置被无端写入，立即回退并重新审视候选判定条件。
- acceptance_criteria:
  - 健康配置（PROJECT_ROOT 目录存在）不触发任何写入，行为字节级不变。
  - 失效配置 + `--project` 指向有效 freely 项目时，config.toml 的 PROJECT_ROOT 被修正为该目录，原命令继续执行。
  - 每次自愈在 `.freely/run/project-root-repair-audit.jsonl` 追加一条含 from/to/reason/timestamp 的记录。
  - 失效配置且无可靠候选时，保持非零退出，但错误文案包含正确路径提示。
  - 新增测试覆盖以上四条，并做迁移后 `doctor`/`live-status` 的端到端验证。
- promotion_gate: 实现完成且新增测试 RED→GREEN 通过，端到端验证通过。
- open_questions: []
- promoted_issue_id: I-20261210T120211Z-A
- promoted_issue_path: docs/B2-docs/runtime/config/raw-20261210T120211Z/issues/I-20261210T120211Z-A.md
- milestone: M-20261210T120211Z-A
- session_refs: []
