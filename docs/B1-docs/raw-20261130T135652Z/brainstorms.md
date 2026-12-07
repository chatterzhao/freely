---
b1_id: B1-20261130T135652Z
phase_state: completed
source_raw: raw-20261130T135652Z
source_url: https://gitee.com/zhaoquan/freely/issues/IKZ4H2
produced_candidate: C-20261130T135652Z-A
created_at: 2026-12-07
---

# B1_IBM: checkpoint-guard 的 bad substitution 回归未真正闭环

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 `docs/`、`bin/`、`.freely/`）:
  - 机制名 `checkpoint-guard` → `docs/system/workspace/scripts/quality/checkpoint-guard`、`bin/checkpoint-guard`、`docs/system/workspace/hooks/pre-commit.sh`、`docs/system/workspace/scripts/tests/test-checkpoint-guard`
  - 症状名 `bad substitution` / `FAIL_ON_REQUIRED` → `checkpoint-guard:7,29,237`、`test-checkpoint-guard`、commit `b678b8204`
  - 语义名 `MSYS` / `declared-but-empty array` → `checkpoint-guard:165-170`、commit `08aa12057`
  - 治理名 `checkpoint` / `dirty budget` → `docs/LAWS.md:76,78`、`docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md`
- 怀疑多份文档：是。`checkpoint-guard` 的语义分散在脚本注释、pre-commit 调用点、单测和 LAWS 四处；单测是唯一把“空数组不得崩溃”固化成可执行断言的地方，不能只看脚本注释就宣布已修。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/quality/checkpoint-guard:165-170`（权重：现状）
  - 历史局部文档: commit `b678b8204` 的 fail-closed 说明与 `test-checkpoint-guard` 旧断言（权重：仅背景）
  - 当前权威恢复点: `docs/LAWS.md:76,78` + 实际可执行的 `test-checkpoint-guard`（权重：当前真相）
- 矛盾清单:
  - `checkpoint-guard` 的生产代码已按 issue 要求避开 `${#arr[@]:-0}`（commit `08aa12057`），但 `test-checkpoint-guard:32` 仍按 `FAIL_ON_REQUIRED=0` 的旧默认写断言；`b678b8204` 已把默认改成 1，导致该单测在任何 run 里都先以 rc=2 退出，根本走不到后面的断言。
  - 因而“生产已修”和“回归可验证”两份说法冲突；以可执行单测为现状，问题仍未闭环。

### 外部锚点（引用原文，至少两类）

- 设计/治理文档: `docs/LAWS.md:76`「当当前 worktree 进入 checkpoint 预警或阻断预算时，下一轮必须先更新对应 continuity artifact」；`:78`「仍持续扩写实现而不形成 checkpoint commit / checkpoint note，视为自治治理退化」。
- 门禁源码注释: `checkpoint-guard:165`「MSYS/Git-Bash treats ${#arr[@]} on a declared-but-empty array as unbound under `set -u`; count only when a first element exists.」
- 既有验收测试: `test-checkpoint-guard:26-27`「clean_output ... grep -q 'checkpoint_required: no'」；`:32-34` 直接对 mixed 输出做 command substitution，未捕获退出码。
- 历史提交: `b678b8204`「checkpoint-guard defaults FAIL_ON_REQUIRED=1」；`08aa12057` 修掉 `${#arr[@]:-0}`。

### 判定（五选一，必须给证据）

**实现未完成**。崩溃本身已被 `08aa12057` 修掉，但唯一覆盖该回归的 `test-checkpoint-guard` 在 `b678b8204` 之后永久 RED（line 32 的 command substitution 以 rc=2 终止脚本），且 `bin/test-all` 的 CORE 未收录该测试。也就是说：生产修复存在，但没有一条能稳定变绿的回归证据，issue 的“daemon/commit 不再因空数组崩溃”仍无法被 CI 证明。

### 与既有断言的冲突

有。`test-checkpoint-guard` 的旧断言假设 `checkpoint-guard` 默认不因 required 退出；现行 fail-closed 契约（`FAIL_ON_REQUIRED=1`）要求 required 时必须 rc=2。冲突的解法不是把默认改回 0（那是放宽门禁），而是让测试显式捕获并断言 rc=2，同时继续断言输出内容。

### 影响面

- `docs/system/workspace/scripts/tests/test-checkpoint-guard`（必须修）
- `bin/test-all` CORE 列表（让回归真正被跑）
- 不改变 `checkpoint-guard` 的阈值、默认 fail-closed 语义或 pre-commit 调用方式

## 0.1 全局适配反思（四问）

- Q1 类别: 流程能力 / 治理元数据修复。修的是门禁回归的可验证性，不是新生命周期。
- Q2 职责边界: `checkpoint-guard` 拥有“是否 required + 退出码”的最终判定；单测只消费该判定，不得复制阈值逻辑。`bin/test-all` 只负责编排，不改变判定。
- Q3 结构性冲突: 按字面“让测试变绿”最容易的办法是把 `FAIL_ON_REQUIRED` 改回 0，但这会要求门禁放宽，属于反设计。正确层是修测试对退出码的消费方式。
- Q4 门禁失配: 现有门禁测的是“门禁脚本是否 fail-closed”，本轮测的是“回归测试是否真的执行到断言”。维度不同，因此不修改 gate 判据，只补测试执行链。

## Input

- raw: `docs/B1-docs/raw-20261130T135652Z/issue.md`
- 平台: Gitee `IKZ4H2`（`[RAW-20261130T135652Z] fix: checkpoint-guard aborts with bash bad substitution`）
- 现象: 非主 dev worktree 的 commit 被 `checkpoint-guard: line 165: ${#scopes[@]:-0}: bad substitution` 阻断。
- 期望: `checkpoint-guard` 在空 scope/story scope 下不崩溃；修复后同一测试方法必须 GREEN。

## Problem

1. 生产侧：`checkpoint-guard` 第 165-170 行已经不再使用非法的 `${#arr[@]:-0}`，改为“先判断首元素存在，再取长度”。崩溃根因已消除。
2. 验证侧：`test-checkpoint-guard` 第 32 行把 mixed 场景直接放进 command substitution；由于 `FAIL_ON_REQUIRED` 默认已改为 1，该命令返回 2，`set -e` 立即终止测试，后面的 `grep` 与 `--staged-only` 断言永远不执行。
3. 编排侧：`bin/test-all` 的 CORE 没有 `test-checkpoint-guard`，所以这条已经 RED 的回归不会在任何常规验证里暴露。
4. 结果：issue 看起来“已修”，实际没有可重复的 GREEN 证据，平台 issue 也无法按“已覆盖”关闭。

## Brainstorm

### Option A: 把 `FAIL_ON_REQUIRED` 默认改回 0，让旧测试通过

- 优点：一行改动，测试立刻变绿。
- 缺点：直接放宽门禁，违反 `b678b8204` 的 fail-closed 契约与 `CONSTITUTION` 对门禁的要求；不可接受。

### Option B: 修测试，显式捕获 rc=2 并保留内容断言；同时把测试纳入 test-all CORE

- 优点：不改门禁语义；把“空数组不崩溃”和“required 时 rc=2”同时钉住；回归真正进入常规验证。
- 缺点：需要同时改测试与编排列表，变更面比一行大，但都在测试资产内。

### Option C: 只改生产代码，把空数组保护改成另一种写法，再补测试

- 优点：能产出生产 diff。
- 缺点：现有写法已经满足 issue 要求；为改而改会增加风险，且没有新的失败证据。否决。

## Decision: Option B

- 生产代码不动：`checkpoint-guard:165-170` 已是对 issue 根因的正确修复。
- 修 `test-checkpoint-guard`：用 `set +e` 捕获 mixed 场景的 rc，断言 rc=2，再断言 `checkpoint_required: yes` 与 `mixed_control_and_product_planes`；对 clean/mixed 输出都显式断言不含 `bad substitution`。
- 把 `test-checkpoint-guard` 加入 `bin/test-all` CORE，确保该回归不再孤立。
- 用同一套测试完成 RED（当前测试在 mixed 处 rc=2 提前退出）→ GREEN（修后全部断言通过）。

## Candidate

- candidate_id: C-20261130T135652Z-A
- status: promoted
- milestone: M-20261130T135652Z-A
- promoted_issue_id: I-20261130T135652Z-A