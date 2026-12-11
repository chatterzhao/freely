---
b1_id: B1-20261210T050048Z
phase_state: completed
source_raw: raw-20261210T050048Z
source_url: https://github.com/chatterzhao/freely/issues/5248
produced_candidate: C-20261210T050048Z-A
created_at: 2026-12-10
---

# B1_IBM: milestone 收口无自动回写且 governance-check 未接入门禁

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（搜 docs/ bin/ .freely/）:
  - 功能名/机制名 `completed_issues` / `milestone 收口` / `milestone-close` → `docs/system/workspace/scripts/runtime/freely:17618/17654`（唯一写队列的代码，仅读/解析，无收口写入方）、`docs/milestones.md`（三种队列写法并存）
  - 门禁名 `governance-check` / `governance-merge-gate` / `pre-push` → `docs/system/workspace/hooks/README.md:41/66`、`docs/system/workspace/scripts/quality/governance-check:220`、`docs/system/workspace/scripts/quality/governance-merge-gate`
  - 字段名 `phase_state` / `queue_for_phase` → `governance-check:220-292`（detector 只认正文 `- phase_state:` 行）
  - raw key `raw-20261210T050048Z` → `docs/B1-docs/raw-20261210T050048Z/issue.md`、平台 GitHub #5248
- 怀疑多份文档: 是。一个能力（milestone 队列模型）同时存在于「当前实现（governance-check + runtime parse）」「历史产物（milestones.md 133+40+128 三种写法）」「治理叙事（milestone-planning-state-maintenance skill）」三处，只读一份必误判。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/quality/governance-check::check_milestone_issue_phase_queue_alignment`（权重：现状 detector）、`docs/system/workspace/scripts/runtime/freely:17618/17654`（权重：现状队列解析）
  - 历史局部文档: `docs/milestones.md` 中 133 个「committed(status: completed)+completed_issues」、40 个「仅 completed_issues」、128 个「仅 committed_issues」（权重：背景 + 待迁移数据，不是规则真源）
  - 当前权威恢复点: I-* frontmatter `phase_state`（权重：当前状态真源）；`docs/system/workspace/hooks/README.md` 的 post-merge audit 语义
- 矛盾清单:
  1. `governance-check` 要求 issue 只出现在一个队列，但仓库 133 个 milestone 的近期惯例是「committed 条目写 status: completed + completed_at，再在 completed_issues 列一次」——规则与惯例直接冲突，detector 即使接入门禁也会全量红。
  2. detector 只认正文 `- phase_state:` 行，而 I-* 文档的状态真源是 frontmatter `phase_state:`——frontmatter-only 的 I-* 被误报 missing phase_state（实例 I-20261209T080840Z-A）。
  3. `docs/system/workspace/hooks/README.md:41` 声称 `governance-check` 是 post-merge audit，但仓库无任何 hook/CI 调用它——文档描述与接线现状不一致。
- 平台 open issue 广搜（`platform-adapter.py search-all "milestone" "收口" "governance-check"`）:
  - github #5248（本 raw，OPEN，doing）— 可证伪断言「无自动回写且 detector 未接线」，验证：支持（本地 grep 证实无写入方、无 hook 调用）。
  - github #5252「全量校准 milestones.md 中与真实状态不符的 milestone/issue 状态」（OPEN）— 可证伪断言「历史数据需要全量校准」，验证：未决（属于数据修复，非本次能力缺陷）。
  - gitee: unknown（读取失败，不得当作无命中）——记 sync debt。
- 多 issue 治理表:
  - #5248 与 #5252 **部分覆盖**：#5252 负责历史数据全量校准（一次性迁移），本 raw 负责收口能力（确定性命令 + 门禁接线 + detector 模型修复 + 本实例收口）。两者用 `freely comment` 交叉引用，禁止静默重叠。
  - 依赖排序：本 raw 的模型定义先行，#5252 的全量校准在后（模型确定后才能批量修）。
- 二元决策: **继续**（方向：先定义唯一队列模型并修 detector，再提供确定性收口命令，并把对齐检查接入强制门禁；#5252 保留为下游数据治理，不吸收进本 raw）。

### 外部锚点（引用原文，至少两类）

- 实现（detector）: `docs/system/workspace/scripts/quality/governance-check:274`「`phase_match = re.search(r"^\s*-\s*phase_state:\s*`?([^`\n]+)`?\s*$", text, re.MULTILINE)`」——只读正文行，不读 frontmatter。
- 实现（写入方缺失）: 全仓 `grep -rn completed_issues docs/system/workspace/scripts bin` 只命中 `runtime/freely:17618/17654` 的读/解析与 `governance-check` 的读校验，无原子写入方。
- 既有治理文档: `docs/system/workspace/hooks/README.md:41`「canonical 治理依赖：hook 时机阻断 + `pr-merge-guarded` 受控 receipt + `governance-check` post-merge audit」——声明了 audit 角色，却未接线。
- 实例证据: `docs/milestones.md` M-20261209T080840Z-A「`- status: active`」「`- phase_state: completed`」且无 `completed_issues`；对应 I-* 已 `phase_state: completed`、平台 closed。
- 既有测试: `docs/system/workspace/scripts/tests/test-governance-check-milestone-phase-queue-alignment` 用正文 `- phase_state:` 构造 fixture，未覆盖 frontmatter-only 与「committed(status: completed)+completed_issues 并存」惯例。

- 判定（五选一，附证据）: **实现未完成 + 设计不完整（bug）**。收口动作只存在于 skill 口头叙事，无执行脚本/无门禁兜底；同时 detector 的队列模型与仓库惯例冲突，导致其不可用。
- 与既有断言的冲突: 有。必须修改 detector 判据模型（把 committed 条目 `status: completed` 视为完成索引而非活跃 committed），并补 frontmatter 读取；这是**修判据模型**，不是绕过或放宽门禁。
- 影响面: `governance-check` 的 `check_milestone_issue_phase_queue_alignment`；新增 `freely milestone-close`；`governance-merge-gate` / pre-push 门禁接线；`docs/milestones.md` 实例 M-20261209T080840Z-A。

## 0.1 全局适配反思（四问）

- Q1 类别: 生命周期变更 + 治理元数据修复 + 流程能力（收口命令）。
- Q2 职责边界: `wt-close` 拥有工位/分支生命周期；I-* 终态由 B2/pr-merge 写入；**milestone 队列回写**目前无 owner。本轮把 owner 明确为新的 `milestone-close` 命令，并由 `governance-merge-gate` 做强制兜底。不把 wt-close 改成第二套回写源（它不知道所有场景）。
- Q3 结构性冲突: 无。按字面实现不会要求「每个 milestone 一个工位」之类反设计；收口命令接受 issue-id 即可，与现有工位模型正交。
- Q4 门禁失配: 现有 detector 测的是「正文 phase_state 与队列字面一致」，本轮变更维度是「frontmatter 真源 + 有效队列成员（status: completed 语义）」。维度不一致 → **先改判据模型**（含历史 133 惯例），再接门禁；不得为接门禁而把 detector 改成 warning。

## Input

- 现象、证据、根因、影响见 `docs/B1-docs/raw-20261210T050048Z/issue.md`。

## Problem

- 已合并并关闭的 I-* 的 milestone 长期停在 `status: active` + `committed_issues`，缺 `completed_at` / `completed_issues` 回写；无任何脚本写入 `completed_issues`，也无强制门禁兜底。
- detector `check_milestone_issue_phase_queue_alignment` 判据模型与仓库惯例冲突（133 项全量 FAIL），且不读 frontmatter `phase_state`，即使接线也会误报。

## Brainstorm

### Option A: 定义有效队列模型 + 修 detector + 提供 milestone-close 命令 + 接入门禁（推荐）

- 模型：committed 条目带 `status: completed` + `completed_at` 视为**完成索引**（历史留痕）；`completed_issues` 为完成索引；活跃 committed = 未标记 completed 的 committed 条目。
- detector：从 I-* frontmatter 读 `phase_state`（兼容正文行回退）；completed 要求「有完成索引且无活跃 committed」，非 completed 要求「有活跃 committed 且无完成索引」。
- 命令：`freely milestone-close <issue-id>` 校验 I-* `phase_state=completed` + 平台 closed + 合并已进 develop，原子回写 committed 条目 status/completed_at 与 completed_issues。
- 门禁：把对齐检查接入 `governance-merge-gate`（强制），并在 pre-push 增加等效检查。
- 优点：一处定义模型、一处执行回写、一处门禁兜底；兼容历史 133 项，不引发全量红。缺点：需改 detector 判据，必须有 RED-GREEN 测试锁定。

### Option B: 把回写直接塞进 `wt-close` 终态

- 优点：改动面小。缺点：wt-close 不知道 I-* 路径/平台状态/develop 合并状态的全量场景；会形成第二套回写源；无法覆盖「合并不在同一工位」的历史漏网。否决。

### Option C: 只修 detector 使其适配当前惯例并接门禁，不提供回写命令

- 优点：最快。缺点：漂移仍会发生，只是门禁能报；不满足「新合并自动进入正确队列」的验收。否决。

### Option D: 全量重写 milestones.md 到单一模型（配合 #5252）

- 缺点：230KB 文档大范围噪声，且与 #5252 重复；本 raw 的价值在能力而非一次性迁移。吸收为下游依赖，不在本次范围。

## Decision: Option A

- 理由：`pre_tests` 可端到端验证「收口命令 + 门禁 + detector」三层；模型兼容历史惯例，避免接门禁后全量失败；#5252 保留为下游数据校准，不重复造轮子。
- 附带：本实例 M-20261209T080840Z-A 用新命令收口，作为 E2E 证据。

## Candidate

- candidate_id: C-20261210T050048Z-A
- status: promoted
- milestone: M-20261210T050048Z-A
