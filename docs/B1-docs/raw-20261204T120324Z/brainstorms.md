---
b1_id: B1-20261204T120324Z
phase_state: completed
source_raw: raw-20261204T120324Z
source_url: https://github.com/chatterzhao/freely/issues/4833
produced_candidate: C-20261204T120324Z-A
created_at: 2026-12-07
---

# B1_IBM: 跨 raw 治理修复通道

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

**关键词族表（≥3 组）**

| 组 | 关键词 | 主要命中 |
|---|---|---|
| GATE 1b / 时间戳 | `GATE 1b`, `timestamp mismatch`, `_extract_ts`, `_branch_raw_key`, `branch_issue_key` | `docs/system/workspace/scripts/quality/governance-merge-gate`（1297–1368 行） |
| 终态收口 | `dropped`, `absorbed`, `platform_state: closed`, `closeout_note`, `promoted_children` | `scripts/lifecycle/raw_metadata_contract.py`、`docs/B1-docs/raw-20261201T093053Z/issue.md`、`docs/milestones.md` |
| 既有豁免 | `legacy_frontmatter_damaged`, `select_repair_only_paths`, `FREELY_SKIP_IBM_GATE`, `governance-only lane` | `governance-merge-gate`（565–596、1248–1255 行）、`docs/system/workspace/scripts/tests/test-governance-structural-repair-exemption.py` |

**怀疑多份文档**：是。同一个「跨 raw 文档修复」至少有三份表述：GATE 1b 的诊断步骤只承认「结构损坏豁免」和「governance-only lane」两条出路；`_branch_raw_key()` 的注释已写「cross-raw governance repair may legitimately touch a historical dropped raw」；而 105048Z 的 I-B 又把 093053Z 实物修正显式移交给本 raw。三者对同一场景给出不同结论。

**三类分层表**

| 层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `docs/system/workspace/scripts/quality/governance-merge-gate` GATE 1b、`legacy_frontmatter_damaged` / `select_repair_only_paths` | 现状真源 |
| 历史局部文档 | `docs/B1-docs/raw-20261201T093053Z/issue.md`、`I-20261201T093053Z-A.md`、`docs/milestones.md` 的 `M-20261201T093053Z-A` | 待修正实物；其 absorbed/completed 状态与 PR review 矛盾 |
| 当前权威恢复点 | `docs/LAWS.md`（一工位一 raw）、gate 源码断言、`test-governance-structural-repair-exemption.py`（豁免的可验证范式） | 当前真相 |

**矛盾清单**

1. GATE 1b 对**所有被触及的 issue 文档**要求时间戳与分支 key 一致，唯一豁免是 `legacy_frontmatter_damaged(baseline_text(...))`；但同一文件 `_branch_raw_key()` 的注释明确承认「A governance repair may legitimately touch a historical dropped raw while the branch ships code for a different raw」。规则与注释相反。
2. GATE 1b 的第 4 条出路（governance-only lane + `FREELY_SKIP_IBM_GATE`）明确写「`bin/` 与 `docs/system/workspace/scripts/` 等实现路径永远拒绝」。因此任何**同时携带代码**的 lane 都无法用该出路修复历史 raw 文档。
3. 105048Z 已交付 post-promotion superseded 收口**能力**（absorbed→dropped、`LINKED_PHASES` 含 `dropped`、gate 识别 `dropped_issues`），但 093053Z 的 raw/I-*/milestone 仍停在 absorbed + completed + `completed_issues`，形成「无落地的完成」。
4. 现有结构损坏豁免只在基线 frontmatter **不可解析**时生效。093053Z 的基线 frontmatter 完全合法，只是属于另一个 key，因此无法复用该豁免。

**二元决策**：继续。不需要引入新状态机，也不需要放宽一工位一 raw 的总原则；只需为「历史终态 raw 的治理修复」增加一条窄、可审计、可测试的例外，并在 GATE 1b 中接线。

### 外部锚点（引用原文，至少两类）

- 设计文档：`docs/LAWS.md`「一个工位一个 raw」；本 raw 的「修复方案 1–3」明确要求给 GATE 1b 增加受支持的跨 raw 治理修复判定并补回归测试。
- 既有验收/门禁：`governance-merge-gate` GATE 1b「timestamp mismatch in …」及其四条诊断步骤；`FREELY_SKIP_IBM_GATE`「bin/ 与 docs/system/workspace/scripts/ 等实现路径永远拒绝」。
- 门禁源码理由：`legacy_frontmatter_damaged` docstring「a broken document may only be fixed by a branch whose key it does not match」——同一死锁的另一种形态，已有受支持解法。
- 既有同类实现：`select_repair_only_paths` + `test-governance-structural-repair-exemption.py` 提供了「窄豁免 + 反向守卫 + RED/GREEN」的可复制范式。
- 现场证据：105048Z 的 `I-20261204T105048Z-B.md`「范围切分」把 093053Z 实物修正移交给本 raw（#4833 / IL0GU4）。

### 判定（五选一，附证据）

- GATE 1b 跨 raw 修复通道：**实现未完成**。源码注释已经承认合法性，但执行路径仍无条件拦截；且与 `FREELY_SKIP_IBM_GATE` 的实现路径禁令叠加成死锁。
- 093053Z 实物修正：**被门禁阻塞**。能力已在 105048Z 交付，但本 lane 是唯一可承接的独立工位，必须先打开通道。

### 与既有断言的冲突

有。GATE 1b 的「timestamp mismatch 即 error」与 `_branch_raw_key()` 注释、105048Z 的范围切分相互冲突。解决方式是**收紧而非放宽**：例外只针对基线已终态（dropped/absorbed + platform_state: closed）、且修复后仍保持终态的历史 raw；活跃 raw 仍按原规则拦截。

### 影响面

`docs/system/workspace/scripts/quality/governance-merge-gate`（GATE 1b 块 + 新 helper）、新增测试 `docs/system/workspace/scripts/tests/test-cross-raw-governance-repair.py`、本 raw 的 B1/B2 治理物、`docs/milestones.md`。历史文档不做批量重写；093053Z 实物修正作为后续增量，待通道验证后落地。

## 0.1 全局适配反思（四问）

- **Q1 类别**：治理门禁能力修复（跨 raw 治理修复通道）。
- **Q2 职责边界**：`governance-merge-gate` 拥有合并判据；`raw_metadata_contract` 拥有 raw 状态真源；本轮只在 gate 内增加「读取基线/当前 frontmatter 并判定终态」的窄 helper，不另造状态机、不改契约。
- **Q3 结构性冲突**：不能简单删掉 GATE 1b 的时间戳检查（会破坏一工位一 raw）。选择按「目标 raw 是否已终态且修复后仍终态」做白名单式放行，并用 warning 留痕。
- **Q4 门禁失配**：现有 `FREELY_SKIP_IBM_GATE` 对实现路径永远拒绝，不能作为本场景出路；新通道必须走完整 lifecycle、带代码也能过，因此必须改 gate 本身而不是绕过它。

## Input

- raw：`raw-20261204T120324Z`（GitHub #4833 / Gitee IL0GU4）
- 来源：105048Z 交付 superseded 能力后，093053Z 实物修正被 GATE 1b 拦截（2026-12-04 自举审计）。
- 相关实物：`raw-20261201T093053Z`、`I-20261201T093053Z-A`、`M-20261201T093053Z-A`、`I-20261204T105048Z-B`。

## Problem

1. 携带代码的 lane 若要修复历史终态 raw 的治理文档，GATE 1b 无条件拦截，且 governance-only 出路禁止实现路径，形成死锁。
2. 缺少受支持的、可审计的跨 raw 治理修复通道，实践中只能再开 lane 或绕过门禁。
3. 105048Z 交付的 superseded 收口能力无落地实物，093053Z 继续误导审计与 milestone 统计。

## Brainstorm

### 选项 A（推荐）：在 GATE 1b 内增加窄豁免 + warning

- 新增 `cross_raw_governance_repair_reason(rel_path, args)`：读取被触及 issue 文档的基线 frontmatter；仅当目标 raw 已 `dropped`/`absorbed` 且 `platform_state: closed`，并且修复后仍保持终态、`promoted_children` 未变时返回理由。
- GATE 1b 在 `legacy_frontmatter_damaged` 之后调用该 helper；命中则 warning + continue，否则维持原 error。
- 复用 `test-governance-structural-repair-exemption.py` 的「helper 直测 + temp git repo + 反向守卫 + 接线断言」范式。
- 优点：最小、可单测、不绕过门禁、不引入新状态。

### 选项 B：放宽 `FREELY_SKIP_IBM_GATE` 允许实现路径

直接违反「实现路径永远拒绝」的硬约束，等于撤销一条收紧过的门禁。否决。

### 选项 C：为每次跨 raw 修复新建独立 governance-only lane

本 raw 本身就是这类 lane，但 GATE 1b 仍拦截；且已终态 raw 需重新开分支，治理语义含糊。否决。

### 选项 D：删除 GATE 1b

会破坏「一工位一 raw」的核心纪律。否决。

## Decision: A

选择最小可验证方案：不动状态机、不绕过门禁、不批量改写历史。核心底线是「单一真源 + 窄豁免 + warning 留痕 + 可 dry-run 的反向守卫」。

## Candidate

- C-20261204T120324Z-A：GATE 1b 跨 raw 治理修复通道（历史终态 raw 的窄豁免 + 回归测试）
