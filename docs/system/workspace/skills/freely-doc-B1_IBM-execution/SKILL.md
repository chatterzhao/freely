---
name: freely-doc-B1_IBM-execution
description: >-
  IBM Framework 第一阶段。消费 raw issue 做 Brainstorm 发散收敛，
  产出 candidate 进入 milestone 规划队列。candidate promote 时通过
  `promoted_issue_id` 提供 I-* issue 的基础信息（key）。B2_IBM
  根据此 key 确定 epic/story、在 milestones.md committed_issues
  生成正式条目（含真实路径）并物化完整文档。
  标准产物：brainstorms.md + candidates.md + milestones.md candidate_issues。

  Use when: `freely wt-create` 命令建好工位之后，需要对 raw issue
  做根因分析、方案评估、scope 判定的预研阶段。触发词："B1"、"预研"、
  "brainstorm"、"candidate"、"分析这个 issue"、"评估方案"。
loop: b1
owner: workflow
supersedes: []
---

# skill:freely-doc-B1_IBM-execution

> 全链路: [skill] freely-workflow-guarded-execution → [cmd] freely feedback → [cmd] freely wt-create（创建工位后cd到工位进行工作） → [skill][here] freely-doc-B1_IBM-execution → [skill] freely-doc-B2_IBM-execution → [skill] freely-test-RED-execution → [skill] freely-dev-loop-execution → [skill] freely-test-GREEN-execution → [cmd] freely pr-create-guarded → [cmd] freely pr-review-guarded → [cmd] freely pr-merge-guarded → [cmd] freely wt-close

## I→B→M 骨架

B1_IBM 是 IBM Framework 第一阶段。I（Input）由 `freely wt-create` 命令准备，`freely-doc-B1_IBM-execution` skill 做 B（Brainstorm）和 M（Milestone）。

| 阶段 | 含义 | 谁准备 | 产物 |
|------|------|--------|------|
| **I** | Input | `freely wt-create` 命令（已物化到工位） | `docs/B1-docs/raw-{key}/issue.md` |
| **B** | Brainstorm | `freely-doc-B1_IBM-execution` skill | `docs/B1-docs/raw-{key}/brainstorms.md`：发散→收敛→决策 |
| **M** | Milestone | `freely-doc-B1_IBM-execution` skill | `docs/B1-docs/raw-{key}/candidates.md`（candidate 文档）+ milestones.md candidate_issues（candidate 的 `promoted_issue_id` 指定 I-* issue 的身份标识） |

> Candidate promote 时，`promoted_issue_id` 字段确定 I-* issue 的 key。值是 `I-{key}-{suffix}`（如 `I-20260508T011858Z-A`），suffix 继承 candidate 的 suffix。`freely-doc-B2_IBM-execution` skill 根据此 key，自行确定 epic/story 后构造完整路径（`docs/B2-docs/{epic-name}/{story-name}/raw-{raw key}/issues/I-{raw key}-{suffix}.md`）并物化文件。B1_IBM 不决定文件放在哪个 epic/story——那是 B2_IBM 的架构决策。

### I：Input — `freely wt-create` 命令准备的 raw issue

`freely wt-create` 命令从两个来源拉取 raw issue 并物化到工位：
- Source 1：`freely.db` chats 表（`chat_type=new-issue, consumed=0`）
- Source 2：平台 API GitHub/Gitee（OPEN issues 含 `raw-{key}`）

**关键**：Source 1 来的 raw issue 还没有 `platform_ids`（尚未 push 到平台）。`freely-doc-B1_IBM-execution` skill 不关心来源，只消费 `docs/B1-docs/raw-{key}/issue.md`。

`freely-doc-B1_IBM-execution` skill 不创建 raw issue。

### B：Brainstorm — 发散→收敛→决策

0. 审视 issue 价值与时效性：确认该 raw issue 仍值得投入。检查其提出时间、是否已被其他 issue/candidate 覆盖、当前项目阶段是否仍相关。若认为已过时或价值不足，写入 brainstorms.md 的 discovery 部分说明理由并标记 dropped，直接终止 B1_IBM 流程。

> **dropped 的举证责任（raw-20261114T095625Z）**：dropped 只允许两种理由——「前提被推翻」或「诉求已被其他 issue/实现覆盖」。判 dropped 必须给出**覆盖者证据**（具体 issue / 实现路径与原文），**禁止**以「研究耗时长 / 历史文档多 / 方向看起来复杂」为由。dropped 的研究结论必须用 `freely comment --issue <raw> --file ...` 留到双平台，避免工位删除后证据丢失。

**raw issue 终态三收束（评审后必须选一；raw-20261205T062047Z）**：

- **继续**：诉求需要实现 → candidate promoted → 进入 milestone / B2 / dev。
- **absorbed**：诉求已被某个 `I-*` 承接（含新建 owner issue）→ 写 `absorbed_into=I-*` 与 `completed_at`，并留本地 brainstorms 记录。
- **dropped**：前提被推翻，或诉求已被其它 issue/实现覆盖且无 I-* owner → 写 `closeout_note` 与 `completed_at`，并用 `freely comment` 把证据留到双平台。
- **终态不变式**：每条 raw issue 必须收敛到 `absorbed|dropped`，且必须留下**本地可搜索记录**（`brainstorms.md` §0 + raw 元数据），并随分支 commit → pr-create → pr-merge 持久化到 `develop`；工位删除后不得丢失。
- **落地顺序**：改 `phase_state` → 提交 B1 文档走 pr-create → merge 持久化 → `freely issue-sync promote-finalize <raw>` 关闭双平台副本（缺凭证时显式记 sync-debt）。
- **禁止**：把 `doc only`（`FREELY_SKIP_IBM_GATE` 的变更类型）当处置态；用 `wt-close --platform-only` 或裸关平台而不落本地记录。

**B0：设计意图审计（先于发散，必做；raw-20261114T031605Z / 广搜增强 raw-20261114T095625Z）**

> 四层审查与 review L0 回答「下层是否忠于上层」「实现是否偏离项目」；
> B0 回答**上层本身该不该这么做**——这是动手前的**决策**，不是合并前的核对。

在 `brainstorms.md` 最前面产出 `## 0. 设计意图审计（先于方案）`，先做**关键词广搜与多文档交叉**，再写四行实质结论。

#### B0 前置：关键词广搜 + 多文档交叉（raw-20261114T095625Z）

「外部锚点」是**读列好的锚点**；广搜是**主动找**。一个功能常有多份文档（当前实现 / 历史局部 / 过期废弃 / 权威恢复点），只读一份必误判。在 §0 先产出：

1. **关键词族表（≥3 组）**：功能名 / 机制名 / 字段名 / 命令名 / 门禁名 / 相关 raw key，分别搜 `docs/`、`bin/`、`.freely/`；记录每组关键词与主要命中文件。
2. **怀疑多份文档**：显式写明「一个功能可能有多份文档，其中可能有局部、过期或废弃版本」，不得只读一份即下结论。
3. **三类分层表**：把命中文件分为「当前生效实现」「历史局部文档」「当前权威恢复点」，说明各自权重——历史文档只作背景，不能当现状。
4. **矛盾清单**：列出「哪两份文档说法冲突、哪份已过期/被后续实现取代」，作为 §0 的强制字段。
5. **二元决策**：P0 结论必须显式写「继续（附方向）」或「dropped（附覆盖它的问题与证据）」，禁止模糊收纳；dropped 按本节举证责任执行并留痕。

#### B0 前置扩展：平台 open issue 广搜 + 多 issue 治理（raw-20261208T063451Z）

本地广搜之外，必须在**当前仓库的两个平台**上按同一组关键词主动检索 open issue：

1. **平台 open issue 广搜表**：执行 `python3 docs/system/workspace/scripts/sync/platform-adapter.py search-all <关键词...>`（或调用 `search_all_platform_open_issue()`），逐平台记录 `platform / issue_id / title / url / 命中关键词 / state`。每个平台独立返回 `ok` 或 `unknown`；`unknown` 表示读取失败，**不得当作「无命中」**。
2. **issue 即 claim**：每条命中的平台 issue 视为**待证伪断言**，不是事实。在表中写「可证伪断言」与「验证结果（支持/推翻/未决）」，并附 URL 与原文引用。
3. **多 issue 治理表（三态）**：把命中 issue 与当前 raw 的关系归类并给出治理动作：
   - **完全合并 / 重复**：同一 claim → 收敛到唯一 owner（继续则 `absorbed_into=I-*`，不做则 `dropped` + 举证），其余 issue 用 `freely comment` 留指向后关闭；
   - **部分覆盖**：保留各自 issue，用 `freely feedback edit` 写明负责范围与交叉引用，禁止静默重叠；
   - **依赖排序**：把 `depends_on` / `blocked_by` 升为候选文档正式字段（本地权威 + 平台 comment 镜像），据此排 milestone / candidate 顺序。
4. **治理动作追问**：§0 结尾必须显式回答「治理动作是什么」——继续 / absorbed / dropped / edit 范围 / 依赖排序，并附 issue URL + 原文证据。沿用 B0 哲学：不新增可被空文本绕过的强制字段门禁，以结构化表格 + 自检钉住。

> 刻意不做硬门禁：以上是**研究动作与结构化表格**，由 AT 钉住模板与自检，不设强制字段门禁（补空文本即可绕过）。纯文档 typo 类 raw 可写「不适用 + 理由」，但不得跳过广搜的思考。
>
> **关单前置（raw-20261208T074051Z）**：研究阶段不设字段门禁，但**任何平台关单**（含 dropped）必须先有已提交的 B1 终态记录——由 `lifecycle/raw_closeout_gate.py` fail-closed 执行。B1 终态记录是关单的可复现理由：它让后续人和 AI 在没有平台凭证时也能重建「为什么这样关」，避免重复立项或无理由重启；缺少它时任何平台关闭都不合法。

四行实质内容：

1. **外部锚点（引用原文，至少两类）**：设计文档 / 既有验收测试（尤其「必须拒绝/必须阻止」类断言）/ 门禁源码注释与理由 / 既有同类实现 / 配置约束；
2. **判定（五选一，附证据）**：设计正确 / 设计不完整 / 实现未完成 / 实现偏差 / bug——五类修法不同，判错就会改错对象；
3. **与既有断言的冲突**：有/无；有则写「为什么必须冲突、谁该改」；
4. **影响面**：会被这个判定改变的契约/门禁/文档。

紧接着回答 **全局适配四问**（`## 0.1`）：

- Q1 类别：生命周期变更 / 副本传播 / 治理元数据修复 / 流程能力？
- Q2 职责边界：和哪个既有机制共享职责？谁拥有最终判定？
- Q3 结构性冲突：按字面实现会不会要求「每个文档一个工位」「每次同步都走 IBM」这类反设计？若是 → 问题定错了层，改问题定义而不是改实现；
- Q4 门禁失配：现有门禁测的维度（路径/身份/存在性）与本轮变更的维度（字段/传播/决策质量）是否一致？不一致 → **先改判据模型，不得绕过门禁，也不得就地放宽**。

纯文档 typo 类 raw 可写「不适用 + 理由」，但不得跳过 B0。
**刻意不做硬门禁**：强制字段会被「补一段空文本」绕过；若日后升级，必须校验锚点能在被引用文件里**逐字命中**，而不是只查字段存在。

**与 review L0 的分工**：B0 是动手前的**决策**（该改设计还是改实现），L0 是合并前的**核对**（有没有降级 / 第二套语义）。两者引用同一套锚点，但 L0 不能替代 B0——到了 review，返工成本已经付过。

1. 读取 `docs/B1-docs/raw-{key}/issue.md`（Input）
2. 读取边界文档：CONSTITUTION.md、LAWS.md、PROJECT_INTENT.md
3. 读取依赖：已有 milestones.md、相关 epics
4. 发散→收敛→决策，产出 `docs/B1-docs/raw-{key}/brainstorms.md`

### M：Milestone — 创建 milestone 节点（M-{key}-A），candidate 入队，决定 I-* 身份标识

1. 从 brainstorms.md 收敛结论产出 `candidates.md`（candidate 文档）。candidate 的 ID 命名规则：`C-{key}-{suffix}`，suffix 从 A 开始递增（C-{key}-A、C-{key}-B...）。**一个 raw issue 通常只有一个 candidate（C-{key}-A）；raw issue scope 过大时拆成多个 candidate。**
2. 在 `docs/milestones.md` 中创建 `## M-{key}-A` milestone 节点，将 candidate 写入 `candidate_issues` 队列。Milestone ID 与第一个 candidate 对齐（M-{key}-A）。
3. Candidate 的 `promoted_issue_id` 字段**决定 I-* issue 的身份标识**。值是 I-* 的 key（如 `I-20260629T095905Z-A`），suffix 继承 candidate 的 suffix（C-{key}-A → I-{key}-A，C-{key}-B → I-{key}-B）。`freely-doc-B2_IBM-execution` skill 根据此 ID 确定 epic/story 后构造完整路径并物化文件。
4. Candidate 路径：`proposed → needs_research → blocked → promoted / absorbed / dropped`
5. 状态变为 promoted 后，handoff 给 `freely-doc-B2_IBM-execution` skill
6. **吸收收口**：raw 进入 `absorbed` 前必须执行 `freely issue-sync promote-finalize <raw_id>`（本地终态 + 关闭评论 + 双平台关闭，幂等）；无平台凭证时不得只改 frontmatter，须显式记 sync-debt 并留下待办（raw-20261206T064906Z）

**candidates.md 示例**（promoted 状态）：

```markdown
# Candidates

## C-20260508T011858Z-A: skill 引导与门禁对齐

- candidate_format_version: v2
- title: 审查 skill 引导与门禁标准的差距
- status: promoted
- decision_reason: #247/#251 开发中反复被门禁拦截，根因是 skill 引导缺失
- next_action: 修改 doc-B1/doc-B2/dev-loop skill → 合并
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - skill:freely-doc-B1_IBM-execution: candidate 格式示例完整可用
  - skill:freely-doc-B2_IBM-execution: I-* issue 示例覆盖全部必需字段
  - skill:freely-dev-loop-execution: pre-tests 结构和产物要求清晰
- promotion_gate: 三个 skill 修改完成且语法无误
- open_questions: []
- acceptance_reviews:
  - reviewer: claude-opus-4.7
  - mode: subagent
  - summary: 审查 #247/#251 门禁拦截历史，确认 skill 修改方向正确
  - verdict: pass
- promoted_issue_id: I-20260508T011858Z-A
- promoted_issue_path: docs/B2-docs/{epic-name}/{story-name}/raw-{raw key}/issues/I-{raw key}-{suffix}.md
- milestone: M-20260508T011858Z-A
- session_refs: []
```

> `promoted_issue_id` 的值是 I-* issue 的 key（如 `I-20260508T011858Z-A`），不含路径。`freely-doc-B2_IBM-execution` skill 根据此 key 确定 epic/story 后构造完整路径并物化文件。

**milestones.md 对应条目**：

```markdown
## M-20260508T011858Z-A
- title: skill gate alignment
- status: active
### candidate_issues
1. `C-20260508T011858Z-A`
- milestone: M-20260508T011858Z-A
- status: promoted
- promoted_issue_id: `I-20260508T011858Z-A`
```

注意 `milestone` 使用 `M-{key}-A` 格式，与 candidate 的 key 一致。candidates.md 和 milestones.md 中的 milestone 名称必须一致。

### 完成自检

- [ ] `brainstorms.md` 包含 discovery、research、decision
- [ ] `brainstorms.md` 含 `## 0. 设计意图审计` 与 `## 0.1 全局适配反思`，且外部锚点 ≥2 条（引用原文）
- [ ] §0 含关键词广搜记录（≥3 组关键词族 + 三类分层 + 矛盾清单）且给出「继续 / dropped」二元决策（dropped 附覆盖者证据）
- [ ] `candidates.md` 每个 candidate 有 status/milestone/decision，且有 `design_verdict` / `anchor_refs`，且 design_verdict 与 §0 判定一致
- [ ] milestones.md candidate_issues 条目已更新
- [ ] 下一跳明确：继续 B1_IBM 还是进入 `freely-doc-B2_IBM-execution`

## 不负责

- 不创建 raw issue（wt-create 负责）
- 不产出 B2_IBM 产物（prd.md、pre-tests.md、tasks.md、code-review）

## 门禁常见坑速查

> 若 gate 报错，先在此表查找匹配项。更多细节见下方规范模板。

| gate 报错关键词 | 原因 | 正确格式 | 示例 |
|-----------|------|---------|------|
| no valid source_candidate / missing a valid source_candidate | source_candidate 需完整文件路径，不能只写 ID | docs/B1-docs/raw-{key}/candidates.md#C-xxx | `docs/B1-docs/20260508T011858Z--skill-gate-alignment/candidates.md#C-20260508T011858Z-A` |
| contains no recognizable candidate heading | candidates.md heading 需 ## 或 ### 开头 | `## C-xxx` | `## C-20260508T011858Z-A: 标题` |
| phase_state is invalid for B1 | raw issue phase_state 合法值 | proposed / absorbed / dropped | `phase_state: absorbed` |
| no absorbed_into field | phase_state=absorbed 时必须写吸收目标 | I-* issue ID | `absorbed_into: I-20260508T011858Z-A` |
| milestone binding missing / unassigned | active candidates(promoted/blocked等)需绑 milestone | M-{key} 并放入 milestones.md candidate_issues | `milestone: M-20260508T011858Z-A` |
| branch does not contain a valid issue key | 分支名需含 raw-YYYYMMDDTHHMMZ 或 I-* key | `feature/raw-{timestamp}-{slug}` | `feature/raw-20260508T011858Z-skill-gate-alignment` |
| next_action is missing / revisit_trigger is missing | pre-IBM 状态(proposed/needs_research/blocked)需写明 | next_action 和 revisit_trigger 字段 | `next_action: 修改 B1 skill → 合并` |

## 规范文档示例(copy-paste可用)

### candidates.md

```markdown
---
candidate_id: C-20260508T011858Z-A
status: promoted
source_raw: raw-20260508T011858Z
created_at: 2026-05-08
milestone: M-20260508T011858Z-A
---

## C-20260508T011858Z-A: 标题

- candidate_format_version: v2
- title: 简短标题
- status: promoted
- design_verdict: 设计正确 / 设计不完整 / 实现未完成 / 实现偏差 / bug（与 brainstorms.md §0 一致）
- anchor_refs: brainstorms.md §0 引用过的锚点，至少两条
- decision_reason: 为什么选这个方案
- next_action: 下一步做什么
- revisit_trigger: 什么条件下重新审视
- acceptance_criteria:
  - 验收条件1
  - 验收条件2
- promotion_gate: 晋级条件
- open_questions: []
- acceptance_reviews:
  - reviewer: reviewer-name
  - mode: plan-subagent
  - summary: 评审摘要
  - verdict: pass
- promoted_issue_id: I-20260508T011858Z-A
- promoted_issue_path: docs/B2-docs/{epic-name}/{story-name}/raw-{raw key}/issues/I-{raw key}-{suffix}.md
- milestone: M-20260508T011858Z-A
- session_refs: []
```

### brainstorms.md

```markdown
---
b1_id: B1-20260508T011858Z
phase_state: completed
source_raw: raw-20260508T011858Z
source_url: https://github.com/owner/repo/issues/123
produced_candidate: C-20260508T011858Z-A
created_at: 2026-05-08
---

# B1_IBM: 标题

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 功能名 / 机制名 / 字段名 / 命令名 / 门禁名 / raw key: <关键词> → <命中文件>
- 怀疑多份文档: 是——显式列出「当前实现 / 历史局部 / 过期废弃 / 权威恢复点」
- 三类分层表:
  - 当前生效实现: <路径>（权重：现状）
  - 历史局部文档: <路径>（权重：仅背景，不能当现状）
  - 当前权威恢复点: <路径>（权重：当前真相）
- 矛盾清单: <哪两份冲突 / 哪份已过期被取代>
- 二元决策: 继续（附方向） / dropped（附覆盖者 issue + 原文证据）
### 外部锚点（引用原文，至少两类）:
  - 设计文档: <文件路径>「<原文>」
  - 既有验收测试: <文件名>「<断言原文>」
  - 门禁源码注释/理由: <文件:行>「<原文>」
  - 既有同类实现: <路径>
- 判定（五选一，必须给证据）: 设计正确 / 设计不完整 / 实现未完成 / 实现偏差 / bug
- 与既有断言的冲突: 有/无；有则写「为什么必须冲突、谁该改」
- 影响面: 会被这个判定改变的契约/门禁/文档

## 0.1 全局适配反思（四问）
- Q1 类别: 生命周期变更 / 副本传播 / 治理元数据修复 / 流程能力
- Q2 职责边界: 与哪个既有机制共享职责，谁拥有最终判定
- Q3 结构性冲突: 按字面实现会不会产生反设计（若是 → 改问题定义）
- Q4 门禁失配: 门禁测的维度与本轮维度是否一致（不一致 → 先改判据模型，不绕过）

## Input
- 来源信息

## Problem
- 问题描述

## Brainstorm
### Option A: 方案A
### Option B: 方案B

## Decision: Option X
- 理由

## Candidate
- candidate_id: C-20260508T011858Z-A
- status: promoted
- milestone: M-20260508T011858Z-A
```
- 不实现代码或测试

## 工作流

1. 确认 Input：工位 `docs/B1-docs/raw-{key}/issue.md` 存在
2. 读取 [entry-and-worktree-checks.md](references/entry-and-worktree-checks.md)
3. 首次进入：按 [candidate-recording.md](references/candidate-recording.md) + [milestone-placement.md](references/milestone-placement.md) 写 brainstorms.md、candidates.md、milestones.md
4. 继续研究：沿用同一 reference 补边界、依赖、next_action、revisit_trigger
5. Candidate 准备 promotion 时做 acceptance review
6. 边界稳定且 promotion gate 满足后，按 [promotion-handoff.md](references/promotion-handoff.md) 交给 `freely-doc-B2_IBM-execution`

## 回流输出

- `status` / `why` / `updated_artifacts` / `next_recommended_route`
- `recovery_context` / `execution_base` / `integration_target` / `depends_on`

## 能力生命周期参考

B1_IBM 是 doc-loop 的第一阶段。doc-loop 只有 review 反馈（无 test——pre-tests.md 是
设计产物，执行在 dev-loop）。review 不通过 → 回 B1/B2 修正。

三环能力生命周期总图（含回环机制）的唯一细节真源：
`docs/system/workspace/three-loop-capability-lifecycle.md`
