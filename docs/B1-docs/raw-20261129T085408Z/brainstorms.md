---
b1_id: B1-20261129T085408Z
phase_state: completed
source_raw: raw-20261129T085408Z
source_url: https://github.com/chatterzhao/freely/issues/4776
produced_candidate: C-20261129T085408Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — expose documented test-lane and check-epics-map commands

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 命令名 `test-lane` → `docs/system/workspace/scripts/runtime/freely`（无 dispatch）、`bin/test-lane`（实现，可执行）、`docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md:49-51`、`.../freely-branch-management/SKILL.md:37`。
  - 命令名 `check-epics-map` → runtime/freely（无 dispatch）、`bin/check-epics-map`（实现，可执行）、`freely-doc-B2_IBM-execution/SKILL.md:317`、`references/issue-materialization-checklist.md:117`。
  - 相邻 dispatch `fleet-status`/`harness-status`/`projections` → runtime/freely:27126 及 exec 透传范式。
  - 契约检查 → `command_name_contract.py`（bin/<cmd> 可执行即可解析）。
- 怀疑多份文档: 是——实现（bin）与 CLI 暴露（dispatch）与文档承诺（skills/AGENTS）三份可能不一致。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/runtime/freely` main() dispatch（缺 test-lane / check-epics-map）；`bin/test-lane`、`bin/check-epics-map` 可执行。
  - 历史局部文档: 无独立历史版本。
  - 当前权威恢复点: 两个 skill 明确要求 `freely test-lane` / `freely check-epics-map`；command_name_contract 语义。
- 矛盾清单: `command_name_contract.py` 以 bin 可执行为判据，因此漏检 dispatch 缺失——与 4773 同源缝隙，非文档互斥。
- 二元决策: 继续（方向：dispatch 暴露两个命令，透传到 bin，并加聚焦回归测试；不改文档迁就 bin）。

### 外部锚点（引用原文，至少两类）:
- 设计文档/入口要求: `docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md:49-51`「freely test-lane ...」；`freely-doc-B2_IBM-execution/SKILL.md:317`「freely check-epics-map」。
- 既有同类实现: `runtime/freely:27126`「fleet-status) cmd_fleet_status "$@" ;;」及 `harness-status) exec "$SELF_ROOT/bin/harness-status" "$@" ;;`、`projections) exec bash "$SELF_ROOT/bin/projections" "$@" ;;`。
- 既有实现: `bin/test-lane`（`--help` 输出 Usage，exit 0）、`bin/check-epics-map --project`（输出 epics-map OK，exit 0）。
- 判定（五选一）: **实现未完成**——两个实现都在 bin，dispatch 未接线。
- 与既有断言的冲突: 无。新增 dispatch 不改 bin 行为，不改 fleet-status。
- 影响面: runtime/freely（dispatch + usage）；新增回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（CLI 命令暴露）。
- Q2 职责边界: runtime dispatch 拥有「哪些 `freely <cmd>` 可达」判定；bin 拥有实现。
- Q3 结构性冲突: 无，仅接线两个既有 bin。
- Q4 门禁失配: command_name_contract 判据不足；补 dispatch + 聚焦测试钉住，不放宽契约。

## Input
- raw issue `raw-20261129T085408Z`（GitHub #4776），kind=fix。
- 现象：`freely test-lane` / `freely check-epics-map` 文档要求存在，但 dispatch 未注册；`bin/test-lane`、`bin/check-epics-map` 可执行。

## Problem
CLI dispatch 缺 `test-lane`、`check-epics-map`，与 canonical skill 的公开命令承诺漂移。

## Brainstorm
### Option A: dispatch 增两个 exec 透传 case + usage 行 + 回归测试
- 优点：最小、与既有范式一致、--project/参数原样透传、不改 bin。
### Option B: 改文档指向 bin
- 缺点：与权威入口承诺冲突。
### Option C: 升级 command_name_contract 强制 dispatch
- 缺点：超出本 raw scope，留后续。

## Decision: Option A
- 理由：符合文档承诺，最小改动，沿用 exec 透传范式；聚焦测试覆盖从仓库根与其他 cwd 调用。

## Candidate
- candidate_id: C-20261129T085408Z-A
- status: promoted
- milestone: M-20261129T085408Z-A
- design_verdict: 实现未完成
