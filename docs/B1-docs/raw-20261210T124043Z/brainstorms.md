---
b1_id: B1-20261210T124043Z
phase_state: completed
source_raw: raw-20261210T124043Z
source_url: https://github.com/chatterzhao/freely/issues/5333
produced_candidate: C-20261210T124043Z-A
created_at: 2026-12-11
---

# B1_IBM: scan 把在研 I-* 误报为文档错位

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（搜 `docs/`、`bin/`、`.freely/`）：
  - `2a_non_terminal` / `LINKED_TERMINAL_PHASES` / `i_non_terminal` → `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:54,201,1091-1103`
  - `promoted_from` / `source_raw` / `absorbed_into` → `task-lifecycle-scan.py:749,774`（read_issues_dir 采集）；`docs/B2-docs/**/issues/I-*.md`（I-* 用 `promoted_from`）
  - `absorbed 承接` / `RAW_TERMINAL_PHASES` → `docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md:54-58`；`task-lifecycle-scan.py:53`
  - 测试锚点 → `docs/system/workspace/scripts/tests/test-task-lifecycle-scan-station-routing.py`、`test-freely-task-source-scan-dedup.py`
- 怀疑多份文档：是。`scan-lifecycle-design.md` 描述阶段语义但非实现；B1/B2 历史讨论仅作背景；实现真源唯一在 `task-lifecycle-scan.py`。
- 三类分层表：
  | 文档 | 层 | 权重 |
  |---|---|---|
  | `task-lifecycle-scan.py`（当前 develop） | 当前生效实现 | 现状真相 |
  | `docs/system/workspace/scan-lifecycle-design.md` | 历史设计说明 | 仅背景 |
  | `freely-doc-B1_IBM-execution/SKILL.md:54-58` | 当前权威语义 | absorbed 定义 |
- 矛盾清单：无文档冲突；缺陷在实现漏读 `promoted_from` 与 absorbed 语义，不是文档漂移。

### 平台 open issue 广搜 + 多 issue 治理

- `platform-adapter.py search-all scan` 已在前轮执行；本轮命中开放同类 claim 仅本 raw（#5333 / IL1Z0K）本身；`https://github.com/chatterzhao/freely/issues/5333` 为当前 owner。
- issue 即 claim：断言「I-* 非终态即为错位」→ 可证伪断言「父 RAW 已通过 absorbed 把工作交给 I-*，非终态属正常在研」→ **支持**：实测 I-20261207T072749Z-A（in_dev / platform open）的父 raw-20261207T072749Z phase=absorbed、platform_state=closed、无 worktree，正是设计中的正常交接态。
- 治理动作：**继续**（修复 scan 的父状态判定），无 absorbed/dropped 重叠。

### 外部锚点（引用原文，≥2 类）

1. `freely-doc-B1_IBM-execution/SKILL.md:54`：「**absorbed**：诉求已被某个 `I-*` 承接（含新建 owner issue）→ 写 `absorbed_into=I-*` 与 `completed_at`」。即 absorbed 是交接，不是工作完成。
2. `task-lifecycle-scan.py:53`：`RAW_TERMINAL_PHASES = {"absorbed", "dropped"}`——absorbed 在 raw 侧已属终态，不能用「raw 非终态」判断 I-* 是否错位。
3. 实现原文 `task-lifecycle-scan.py:1091-1103`：`for i_iss in i_issues: phase = i_iss["phase_state"]; if phase not in LINKED_TERMINAL_PHASES: items.append(... 2a_non_terminal ...)`——完全未读父关系。
4. 数据缺口：read_issues_dir 对 linked 只采集 `source_raw` / `source_candidate`（`:774-776`），而 I-* 实际用 `promoted_from: raw-*`；当前实现连父 key 都拿不到。

- 判定（五选一，附证据）：**实现未完成 + 实现偏差**——设计（absorbed=交接）正确，但 scan 既没采集 `promoted_from`，也没按父 RAW 状态判定。
- 二元决策（Decision:）：**继续**——修 I-* 循环：由 `promoted_from`/`source_raw`/`I-{key}` 推导父 raw_key；父 RAW 处于 absorbed 交接、非终态、有 active worktree、或关系不可考证时一律跳过（正常在研）；仅父 RAW 已真正终结（dropped 且无在研子项/工位）却仍有非终态 I-* 时上报。
- 与既有断言的冲突：无。不改任何门禁/契约，只改 scan 只读派生视图。
- 影响面：`task-source-scan` 的 items/summary/by_station；Manager 不再收到在研 I-* 的假任务。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（scan 派生视图的假任务过滤）。
- Q2 职责边界：父子关系与生命周期语义归 B1/raw_closeout_gate；scan 只消费，不得另造「I-* 非终态=错位」的第二判定。
- Q3 结构性冲突：无。不需要「每个在研 I-* 一个工位」之类反设计。
- Q4 门禁失配：现有门禁测字段/身份，本轮改决策质量；改的是判据模型（引入父状态），不是放宽门禁。

## Input

- `docs/B1-docs/raw-20261210T124043Z/issue.md`（GitHub #5333 / Gitee IL1Z0K）

## Research / Decision

- 证据与判定见 §0；继续，产出 C-20261210T124043Z-A。
