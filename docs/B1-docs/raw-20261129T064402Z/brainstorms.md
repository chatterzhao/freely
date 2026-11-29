---
b1_id: B1-20261129T064402Z
phase_state: completed
source_raw: raw-20261129T064402Z
source_url: https://github.com/chatterzhao/freely/issues/4768
produced_candidate: C-20261129T064402Z-A
created_at: 2026-11-29
---

# B1_IBM: dropped docs-only closeout lane

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 `docs/` `bin/` `.freely/`）:
  1. **状态/字段名**：`phase_state`、`dropped`、`closeout_note`、`completed_at`、`absorbed_into` → `docs/system/workspace/scripts/sync/raw_metadata_contract.py:180-210`（终态硬要求）、`docs/system/workspace/scripts/quality/governance-merge-gate:965,1065-1084`（合法相位 + dropped 校验）、`docs/system/workspace/scripts/worktree/phase_gate.py:40-78`（读相位 + 判据）。
  2. **门禁/命令名**：`Step 0b`、`phase gate`、`pr-create-guarded`、`pr-review-guarded`、`pr-merge-guarded`、`wt-close`、`pretests-retirement-gate`、`freely_wt_assert_raw_reconciled_readonly` → `scripts/worktree/pr-create-guarded:55-112,233-288,291-358`、`scripts/worktree/wt-close:600-688`、`scripts/worktree/worktree-common.sh:306-348`、`bin/pretests-retirement-gate`。
  3. **对账/诊断码**：`content_diverged`、`missing_local_title`、`missing_replica`、`non_canonical_title`、`require_local`、`fingerprint_no_labels` → `scripts/lifecycle/raw-reconciliation-gate.py:58-109`、`scripts/lifecycle/raw_reconciliation.py:150-230`、`scripts/sync/raw_title_contract.py`。
  4. **相关 raw key**：`raw-20261128T125145Z`（#4762，phase_gate 前身）、`raw-20260717T121710Z`（#3977，首个受害者）、`raw-20261114T095625Z`（dropped 举证责任）、`raw-20261114T101138Z`（经典 dropped 做法）、`raw-20260621T090002Z`（#3210，覆盖者）→ `docs/B1-docs/<key>/issue.md`、`.freely/goal-arch-debt.md`。

- 怀疑多份文档: 是——同一件事存在（a）当前生效门禁实现、（b）#4762 刚建立的 dropped 文档通道、（c）2026-11 之前的"dropped 不进 develop"历史结论。只读（c）会得出与现代治理相反的结论。

- 三类分层表:
  - **当前生效实现**（权重：现状）：`phase_gate.py:1-9,55-78`、`pr-create-guarded:62-65`、`raw-reconciliation-gate.py:91-103`、`raw_reconciliation.py:192-204`、`wt-close:610-661`、`governance-merge-gate:1065-1084`、`worktree-common.sh:306-348`。
  - **历史局部文档**（权重：仅背景）：`docs/B1-docs/raw-20261114T101138Z/issue.md:67,110`（"dropped 不做 PR、本地抹除痕迹、平台评论唯一审计"）；`docs/system/workspace/scripts/tests/test-wt-close-dropped-closeout.py:9-10`（同向断言）。
  - **当前权威恢复点**（权重：当前真相）：`docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md:47-49`（dropped 两种理由 + 证据留痕）、`docs/B1-docs/raw-20261128T125145Z/candidates.md`（#4762 决策：判定证据须进 develop，避免下一轮 triage 重复讨论同一批 raw）。

- 矛盾清单:
  - **范式冲突（必须先决断）**：`raw-20261114T101138Z/issue.md:67,110` 要求 dropped "不做 PR、本地抹除痕迹、证据只留平台"；#4762（`raw-20261128T125145Z`，已合并 `b4bc3d49f`）建立 "dropped 判定文档以 docs-only PR 进 develop"。两者并存且都自称正统。本判定取后者：理由是可核查性——平台评论随工位删除后不可 diff、不可被下一轮 triage 复用。
  - **防护存在但覆盖不全（含一次自我修正）**：初查 `scripts/tests/` 顶层未见 `t-phase-gate-01.sh`，据此误判「保障悬空」。复核 `scripts/tests/unit/` 后确认该测试**真实存在**：`tests/unit/t-phase-gate-01.sh:19-44` 解析 `phase_gate.GOVERNANCE_DOC_PREFIXES`，并从 `governance-merge-gate` 的 `if phase == "dropped" and changed_paths:` 块里正则提取全部 `p.startswith(...)` 前缀，断言两集合**完全相等**。可见 `phase_gate.py:24-26` 的注释准确，白名单已被锁死。真正的缺口不是漂移防护，而是该测试**只覆盖 Step 0b**，未覆盖 lane 在副本对账 / review / wt-close 的消费点。
  - **事实与推断的区分**：本 issue 的起点论断"被拦的是漂移"经实测否证——对 `raw-20260717T121710Z` 跑 gate 得仅 `local` 维度诊断，无任何 platform scope 诊断，说明双平台副本一致，被拦的是 closeout 文档的固有形态。

- 二元决策: **继续**。方向：建立 lane 判据单一真源，四命令消费；不新增 dropped 语义、不放宽平台事实判定。

### 外部锚点（引用原文，至少两类）

- **设计文档**：`docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md:47-49`「dropped 只允许两种理由——「前提被推翻」或「诉求已被其他 issue/实现覆盖」……dropped 的研究结论必须用 `freely comment --issue <raw> --file ...` 留到双平台，避免工位删除后证据丢失。」
- **门禁源码注释**：`docs/system/workspace/scripts/worktree/phase_gate.py:6-9`「absorbed -> allow (caller still runs replica reconciliation) / dropped + docs only -> allow (closeout docs carry judgment evidence) / dropped + code path -> deny (dropped must never carry implementation)」。
- **既有验收测试**：`docs/system/workspace/scripts/tests/unit/t-phase-gate-01.sh:19-44`（白名单集合等价断言，证明"单源"是可测的）、`docs/system/workspace/scripts/tests/test-pr-create-dropped-closeout.py`（Step 0b 四象限）、`test-wt-close-dropped-closeout.py`（wt-close 对 dropped 的既有断言）。
- **既有同类实现**：`docs/B1-docs/raw-20261128T125145Z/candidates.md`「下游门禁已承认 dropped 判定文档可合并，上游创建门禁未给入口；判据应看「是否夹带代码」而非 phase 名称。」
- **实测 receipt**（本次复现）：
  ```
  ok=False decision=block
   - local content_diverged | local canonical content differs from platforms
   - local missing_local_title | .../raw-20260717T121710Z/issue.md: no H1 ...
  ```
  无 platform scope 诊断 → 平台事实健康。

- **判定（五选一，必须给证据）**：**设计不完整**。dropped 的治理语义（B1 skill §49 + `phase_gate.py`）是正确且自洽的；缺的是支撑它的流程通路——`pr-create` 只补了 Step 0b 一步（#4762），副本对账、review 签名、pretests、pr-review、wt-close 五处仍按 absorbed 设计，导致"允许建 PR"变成"建了也合不了"。这不是某条门禁写错，是判据模型覆盖面不足。

- **与既有断言的冲突**: 有，且必须冲突。`test-wt-close-dropped-closeout.py:9-10` 与 `raw-20261114T101138Z/issue.md:67` 断言"dropped 不进 develop"。本次确立"dropped 判定文档进 develop"，两者互斥。谁该改：**历史断言该改**——因为它建立时 develop 尚无判定证据通道，而 #4762 之后通道已存在；保留旧断言会让每一轮 triage 反复重判同一批 raw。改动方式：既有测试从"断言拒绝"改为"断言进入 lane 后放行"，并保留"dropped + 代码 → 拒绝"的原断言。

- **影响面**: `phase_gate.py`（单源化）、`governance-merge-gate`（消费同一常量）、`raw-reconciliation-gate.py` + `raw_reconciliation.py`（local 维度按 lane 降级）、`worktree-common.sh:306-348`（传 lane）、`pr-create-guarded:233-357`（review/pretests）、`pr-review-guarded`（I-* 发现）、`wt-close:610-661`（相位 + 测试工位）。契约层零改动：dropped 定义、终态字段要求、平台关闭语义均不变。

## 0.1 全局适配反思（四问）

- **Q1 类别**: 流程能力。不是生命周期变更（相位集合与终态字段不变），不是副本传播（平台侧语义不动），不是治理元数据修复（不改任何 issue 的判定结论）。
- **Q2 职责边界**: 与 `phase_gate.py`（Step 0b 判据）和 `governance-merge-gate`（merge 侧 dropped 校验）共享职责。**最终判定权归一处**：`dropped_lane.classify()`。各命令只能消费 verdict，不得自建判据——否则就是本 issue 要消除的漂移源。
- **Q3 结构性冲突**: 有风险，且已识别。若按字面"每个门禁加一个 dropped 特判"实现，7 处判据各自演化 → 任意一处漏改就回归，且无法被单一测试锁死。这是反设计。**改问题定义**：不写 7 个 if，写 1 个判据 + 7 个消费点。
- **Q4 门禁失配**: 是，且是本 issue 的根因。现有门禁测的维度是**实现产物**（B2 文档、测试证据、五阶段签名、dev↔test 一致性），本轮变更的维度是**判定证据**（brainstorms/issue 的 phase_state 与 closeout_note）。维度不同 → 按 Q4 要求**先改判据模型，不得绕过门禁，也不得就地放宽**。本轮即为判据模型改造，不做任何 `--force` / `--allow-degraded` / 手工 close。

## Input

- 来源：`freely feedback` 创建，raw-20261129T064402Z，GitHub #4768 / Gitee IKYQPQ。
- 触发事实：`fix/raw-20260717T121710Z-cluster-drop-verdict`（11 条 dropped 判定文档，PR #4765 / Gitee #167）在 Step 0b 放行后，卡在 pr-merge Step 4/4 副本对账。
- 前置工作：#4762（`raw-20261128T125145Z`，已合并 `b4bc3d49f`）完成 Step 0b 半步。

## Problem

- **表症**：dropped 判定文档无法合入 develop，报 `content_diverged` + `missing_local_title`。
- **根因**：`raw-reconciliation-gate.py:94-103` 与 `raw_reconciliation.py:192-204` 把 local issue.md 当作**平台镜像**做逐字段比对，而 dropped closeout 的 issue.md 是**判定证据**（正文为根因/方案/证据，无 H1，必然与平台原文不同）。范畴错误，不是数据漂移。
- **放大因素**：同一范畴错误在 review 签名、pretests 证据、pr-review I-* 发现、wt-close 相位与测试工位四处重复出现；每处都按"实现已完成"假设设计。

## Brainstorm

### Option A: 单源 lane 判据 + 各命令消费（采纳）

- 新增 `dropped_lane.py`（lifecycle 层），导出 `GOVERNANCE_DOC_PREFIXES`、`classify(phase_state, changed_paths)`、`detect(project, raw_key, base)`。
- `phase_gate.py` 与 `governance-merge-gate` 改为引用同一常量；`raw-reconciliation-gate.py` 接受 lane 判定后跳过 local 维度；`worktree-common.sh` 在调 gate 前先 detect；`pr-create` / `pr-review` / `wt-close` 各自消费同一 verdict。
- 优点：判据一处定义、一处测试；新增门禁必须消费它，否则测试会暴露"未注册的消费点"。
- 代价：跨 5 个文件改动，需配 4 象限 AT。

### Option B: 每个门禁各自加 dropped 特判（否决）

- 优点：改动局部、单文件可读。
- 否决理由：7 份判据独立演化，Q3 反设计；`phase_gate.py:24-26` 的注释承诺之所以可信，仅因为 `tests/unit/t-phase-gate-01.sh:19-44` 真的在执行集合等价断言——没有这条测试，7 处特判必然漂移。

### Option C: 扩大 dropped 白名单，允许携带门禁脚本（否决）

- 优点：本工位可直接自举，无需前置工位。
- 否决理由：等于给 dropped 开"可改门禁"的后门——任何被 drop 的 issue 都能顺手改判定逻辑。破坏"dropped must never carry implementation"的唯一边界。

### Option D: 手工强推本簇（`wt-close --force`）（否决）

- 优点：立刻收口。
- 否决理由：develop 不留判定证据，下一轮 triage 会重判同一批 raw（#4762 决策正是为消除此循环）；且与"以后遇到 dropped 能正常完成"的目标相反。

### Option E: 让 closeout 文档符合镜像要求（补 H1 + 同步正文到平台）（否决）

- 优点：不改任何门禁。
- 否决理由：① 已关闭平台 issue 不允许改正文，双平台无法同步；② 判定证据会被迫退化成平台原文的副本，失去"为什么 drop"的信息；③ 属于内容自愈，违反"只读门禁不自愈"。

## Decision: Option A

- 理由：Q4 要求改判据模型而非绕过；Q3 要求单源而非 7 个 if；Option B/C/D/E 分别在漂移、后门、证据丢失、语义退化上不可接受。
- 落地顺序（自举悖论的唯一解）：lane 先以**本工位**（feature，可带代码）合入 develop，`fix/raw-20260717T121710Z-cluster-drop-verdict` 随后 rebase，成为首个真实走通的 dropped docs-only closeout。

## Candidate

- candidate_id: C-20261129T064402Z-A
- status: promoted
- milestone: M-20261129T064402Z-A
- 下一跳：`skill:freely-doc-B2_IBM-execution`
