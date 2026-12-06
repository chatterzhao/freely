---
b1_id: B1-20261129T083846Z
phase_state: completed
source_raw: raw-20261129T083846Z
source_url: https://github.com/chatterzhao/freely/issues/4773
produced_candidate: C-20261129T083846Z-A
created_at: 2026-12-06
---

# B1_IBM: fix — expose the documented wt-fleet-status command

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 命令名 `wt-fleet-status` → `docs/system/workspace/scripts/runtime/freely`（无 dispatch case）、`bin/wt-fleet-status`（实现，可执行）、`AGENTS.md:106`、`docs/system/workspace/skills/freely-worktree-hygiene-supervision/SKILL.md`、`.../freely-multi-worktree-supervision/SKILL.md`。
  - 相邻命令 `fleet-status` → `runtime/freely:27126`（`fleet-status) cmd_fleet_status "$@" ;;`）、`runtime/freely:1105`（usage）。
  - 契约检查 `command_name_contract` → `docs/system/workspace/scripts/tests/command_name_contract.py`（bin/<cmd> 可执行即视为可解析）。
  - 文档承诺来源 → `bin/freely` 头部注释、`docs/system/workspace/commands.md`。
- 怀疑多份文档: 是——「命令实现（bin/wt-fleet-status）」「CLI 暴露（runtime dispatch）」「文档承诺（AGENTS/skills）」三份可能不一致。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/runtime/freely` main() dispatch case 块（现状）；`bin/wt-fleet-status`（可执行实现）。
  - 历史局部文档: issue 正文引用 `runtime/freely:27118-27159` 为旧行号，仍是同一 dispatch 区域（仅背景）。
  - 当前权威恢复点: `AGENTS.md:106` 与两个 supervision skill 明确要求 `freely wt-fleet-status`；`command_name_contract.py` 的解析语义。
- 矛盾清单: `command_name_contract.py` 以「bin/<cmd> 可执行」为可解析判据，因此 `freely wt-fleet-status` 即便 dispatch 缺失也不会被该静态契约拦截——这正是文档承诺与 CLI dispatch 之间漏检的缝隙，不构成文档互斥，而是判据不足。
- 二元决策: 继续（方向：在 runtime dispatch 暴露 `wt-fleet-status`，透传 `--project` 到 `bin/wt-fleet-status`，并加聚焦回归测试；不改文档去迁就 bin 入口，因为 AGENTS/skills 是权威入口承诺）。

### 外部锚点（引用原文，至少两类）:
- 设计文档/入口要求: `AGENTS.md:106`「freely wt-fleet-status」。
- 既有同类实现（dispatch 模式）: `docs/system/workspace/scripts/runtime/freely:27126`「fleet-status) cmd_fleet_status "$@" ;;」以及 `harness-status) exec "$SELF_ROOT/bin/harness-status" "$@" ;;`、`projections) exec bash "$SELF_ROOT/bin/projections" "$@" ;;` 的 exec 透传范式。
- 既有实现: `bin/wt-fleet-status` 可直接运行并输出 WORKTREE 表（实测 exit 0）。
- 既有验收测试线索: `docs/system/workspace/scripts/tests/command_name_contract.py`「A promised command resolves when it is a first-level case label ... or an executable bin/<cmd>」。
- 判定（五选一，必须给证据）: **实现未完成**——实现已在 bin/wt-fleet-status，但 runtime dispatch 未暴露 `freely wt-fleet-status`；不是设计正确，也不是设计不完整。
- 与既有断言的冲突: 无。新增 dispatch 不改变 `freely fleet-status` 行为，也不削弱 command_name_contract。
- 影响面: `docs/system/workspace/scripts/runtime/freely`（dispatch + usage）；新增回归测试；docs/skills 无需改。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（CLI 命令暴露）。
- Q2 职责边界: runtime/freely 的 main() dispatch 拥有「哪些 `freely <cmd>` 可达」的最终判定；bin/wt-fleet-status 拥有实现。二者职责分离，补一层 dispatch 透传即可。
- Q3 结构性冲突: 无。只是把一个已存在的 bin 命令接到 dispatch，不引入反设计。
- Q4 门禁失配: command_name_contract 的判据（bin 可执行即可）与本轮「必须经 `freely` 可达」维度不完全一致；正确做法是补 dispatch 并新增聚焦测试钉住该契约，而不是放宽/绕过契约。

## Input
- raw issue `raw-20261129T083846Z`（GitHub #4773 / Gitee 同步），kind=fix，severity=P2。
- 现象：`freely wt-fleet-status --project <root>` 返回 unknown command（exit 1）；`bin/wt-fleet-status --project <root>` 正常（exit 0，输出 WORKTREE 表）。

## Problem
CLI dispatch（`docs/system/workspace/scripts/runtime/freely` main() case 块）缺少 `wt-fleet-status`，而 AGENTS.md 与多个 canonical skill 将 `freely wt-fleet-status` 作为权威命令。文档承诺与 CLI 暴露漂移。

## Brainstorm
### Option A: 在 runtime dispatch 增加 `wt-fleet-status) exec "$SELF_ROOT/bin/wt-fleet-status" "$@" ;;`
- 优点：最小改动；沿用 harness-status/projections 的 exec 透传范式；`--project` 等参数原样透传；不改 fleet-status。
- 缺点：runtime 是历史大文件（AGENTS 要求勿追加新功能）——但此处是既有命令的接线，非新功能。
### Option B: 修正 AGENTS/skills/commands.md，改指 `bin/wt-fleet-status`
- 优点：不动 runtime。
- 缺点：与权威入口承诺冲突；下游 agent 仍会尝试 `freely wt-fleet-status`；治标。
### Option C: 同时在 command_name_contract 增加「必须有 dispatch case」的检查
- 优点：根治漏检。
- 缺点：影响面超出本 issue；可留作后续增强，本轮用聚焦回归测试钉住即可。

## Decision: Option A（+ 聚焦回归测试）
- 理由：符合权威文档承诺，改动最小，沿用既有 exec 透传范式；回归测试同时校验 dispatch 静态存在与端到端可调用（含从其他 cwd 用 --project），覆盖 issue 的三条验收。
- B/C 不采纳：B 与权威入口冲突；C 超出本 raw scope，可作为后续 issue（record 在 boundary）。

## Candidate
- candidate_id: C-20261129T083846Z-A
- status: promoted
- milestone: M-20261129T083846Z-A
- design_verdict: 实现未完成
