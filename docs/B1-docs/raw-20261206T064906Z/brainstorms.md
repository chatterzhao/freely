---
b1_id: B1-20261206T064906Z
phase_state: completed
source_raw: raw-20261206T064906Z
source_url: https://github.com/chatterzhao/freely/issues/4860
produced_candidate: C-20261206T064906Z-A
created_at: 2026-12-05
---

# B1_IBM: 吸收未同步缺归属与处置引导

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 `docs/`、`bin/`、`.freely/`）：
  - 功能/机制名 `promote-finalize` / `absorb the raw and close it everywhere` / `promoted_children` → `bin/issue-sync.d/cmd-promote-finalize.sh:3-63`、`bin/issue-sync:181`、`docs/system/workspace/commands.md:271`；三个 workflow/IBM SKILL（`freely-workflow-guarded-execution`、`freely-doc-B1_IBM-execution`、`freely-doc-B2_IBM-execution`）命中 0 次。
  - 字段名 `content_diverged` / `suggested_command` / `non_canonical_title` → `docs/system/workspace/scripts/lifecycle/raw_reconciliation.py:153,201,215`、`docs/system/workspace/scripts/worktree/worktree-common.sh:299-301`、`docs/system/workspace/scripts/tests/test-raw-title-normalize.py:191-193`。
  - 报错名 `resolve explicitly` / `raw replicas are inconsistent` → `docs/system/workspace/scripts/worktree/pr-create-guarded:113`、`pr-review-guarded:196`、`pr-merge-guarded:809`、`wt-close:646`；历史 same-symptom B1：`docs/B1-docs/raw-20261116T050414Z/`、`raw-20261110T093145Z/`、`raw-20261113T084851Z/`。
  - 现场 raw key `raw-20261206T003924Z` → `docs/B1-docs/raw-20261206T003924Z/issue.md`、`brainstorms.md`、commits `bc7265e8a`/`f3de385cf`/`71e137604`；本次事故就是手工写 `absorbed` 后平台仍 open。
- 怀疑多份文档：是。一个同步机制同时存在于当前实现、历史局部 B1、权威契约文档三类文本中；不得只读其中一份就判定。
- 三类分层表：
  - 当前生效实现：`bin/issue-sync.d/cmd-promote-finalize.sh`、`docs/system/workspace/scripts/lifecycle/raw_reconciliation.py`、`docs/system/workspace/scripts/worktree/pr-create-guarded`（权重：现状）。
  - 历史局部文档：`docs/B1-docs/raw-20261116T050414Z/issue.md`（抱怨只倒 JSON receipt）、`docs/B1-docs/raw-20261110T093145Z/issue.md`（H1 导致 content_diverged）、`docs/B1-docs/raw-20261113T084851Z/issue.md`（comment 块被 pull 冲掉）（权重：背景，不能当现状；这些问题的修复已合并，但「不指路」症状仍在）。
  - 当前权威恢复点：`docs/system/workspace/replica-metadata-contract.md`（决策 A：副本字段由 issue-sync 写、跨 raw 走治理车道）、`docs/system/workspace/commands.md:271`（命令真源）、`docs/system/workspace/scripts/worktree/worktree-common.sh:295-302`（suggested_command 的统一渲染出口）（权重：当前契约）。
- 矛盾清单：
  - `commands.md:271` 明确列出 `promote-finalize`，但 B1/B2/workflow 三个 SKILL 与 full-chain 图均未出现该命令；引导层与命令真源冲突。
  - `ibm-framework.md:211-214` 的 sync 触发表有 `phase_state 变更 → issue-sync update`，却没有「raw 吸收 → promote-finalize」一行；这使手工改 frontmatter 看起来被允许。
  - `raw_reconciliation.py:153` 给 `non_canonical_title` 带了 `suggested_command`，而 `content_diverged`（:201/:215）没有；同类诊断结构不一致。
  - `pr-create-guarded:113` 只打印「resolve explicitly」，与历史 B1 `raw-20261116T050414Z` 已识别的「不指路」问题重复出现。
- 二元决策：继续。方向 = 只补「归属引导 + 可操作诊断」，不改任何判定逻辑（`ok` / `decision` / fail-closed 一字节不动）。

### 外部锚点（引用原文，至少两类）

- 设计文档：`docs/system/workspace/ibm-framework.md:209-214` 表格现有行「candidate promoted → I-* | `issue-sync promote` | B1_IBM 收口时脚本调用」与「phase_state 变更 | `issue-sync update` | daemon worker 完成状态更新后」——唯独没有 raw 吸收行。
- 既有验收测试：`docs/system/workspace/scripts/tests/test-raw-title-normalize.py:191-193` 断言「diagnostic carries suggested_command」——证明「诊断带建议命令」已是本仓库既定可测契约。
- 门禁源码注释/理由：`docs/system/workspace/scripts/worktree/pr-create-guarded:105-107` 注释「Other facts (ambiguous / content_diverged / missing) are never auto-repaired」；`docs/system/workspace/scripts/lifecycle/raw_reconciliation.py:134-137` 注释「Actionable, write-free diagnostic … a title defect is a fact, but callers decide when to repair it」。
- 既有同类实现：`docs/system/workspace/scripts/worktree/worktree-common.sh:299-301` 已经会把 `suggested_command` 渲染成 `[raw-reconciliation] 修复命令: …`；新增字段无需新渲染机制。
- 现场实现：`bin/issue-sync.d/cmd-promote-finalize.sh:3` 注释「absorb the raw and close it everywhere」，:51-63 说明失败时留 absorbed/open 供幂等重试——正向路径已存在且幂等。

- 判定（五选一，必须给证据）：**实现未完成**。机制（promote-finalize、suggested_command 渲染）已存在且幂等；缺的是把它接入 B1/B2/workflow 引导与 `content_diverged` 诊断字段，属于能力已建但未接线，不是设计方向错误。
- 与既有断言的冲突：无。所有「必须阻断」断言保持原样；本变更只增加引导信息与诊断字段。
- 影响面：`docs/system/workspace/skills/freely-{workflow-guarded-execution,doc-B1_IBM-execution,doc-B2_IBM-execution}/SKILL.md`、`docs/system/workspace/commands.md`、`docs/system/workspace/ibm-framework.md`、`docs/system/workspace/scripts/lifecycle/raw_reconciliation.py`、`docs/system/workspace/scripts/worktree/pr-create-guarded`、对应回归测试。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（吸收归属引导）+ 治理元数据修复（诊断字段）；不涉及生命周期状态机变更。
- Q2 职责边界：最终判定仍由 `raw_reconciliation.reconcile()` 独占；平台写仍由 `issue-sync promote-finalize` / `cmd_close` 独占；本次只在判定旁挂「建议命令」文本，不替调用方执行。
- Q3 结构性冲突：无。不要求「每个文档一个工位」，也不让每次同步都走 IBM；只是把已有的单一入口写进引导。
- Q4 门禁失配：现有门禁测「副本内容是否一致」，本轮改的是「诊断是否可操作」。维度一致——新增字段不参与 `ok/decision`，仍由同一只读门禁判定。

## Input

- 来源：平台 issue `raw-20261206T064906Z`（GitHub #4860 / Gitee IL0RUG，P1），由 `freely wt-create --source platform` 物化。
- 触发现场：`raw-20261206T003924Z` 在无平台凭证环境手工编辑 frontmatter 完成吸收，平台副本停留 open；`pr-create-guarded` Step 0b 只报「resolve explicitly」，最终靠人工 `issue-sync update` + `issue-sync close` 放行。

## Problem

- 缺口一：吸收步骤无归属。`promote-finalize` 在 8 个 SKILL 中零命中，`ibm-framework.md` sync 触发表缺行，导致手工改 frontmatter 成为事实上的合法路径。
- 缺口二：`content_diverged` 诊断不携带 `suggested_command`；`pr-create-guarded` 失败文案不含具体命令与特征判据。
- 两者都在引导/诊断层，门禁 fail-closed 判定本身正确且不得改动。

## Brainstorm

### Option A：只补报错引导（零行为变化）

给 `content_diverged` 诊断加 `suggested_command`，并在 `pr-create-guarded` 失败块追加两条命令与「本地 absorbed + 平台 open ⇒ 未走 promote-finalize」判据。优点：最小、可测、不动状态机。缺点：不修「为什么有人手工改 frontmatter」的上游归属问题。

### Option B：只补流程文档归属

在 B1/B2/workflow SKILL、`commands.md` 全链路图、`ibm-framework.md` 触发表写明「吸收必须执行 `issue-sync promote-finalize`；无凭证时记 sync-debt，不得只改 frontmatter」。优点：修根因。缺点：已经卡在门禁前的执行者仍只看到不可操作报错。

### Option C：合并 update+close 成 `issue-sync reconcile` 或让门禁自动修复

否决。`update` 是显式 operator 命令，`close` 有独立终态门；合并削弱可诊断性与单一路径。只读门禁自动写平台会违反 `raw-reconciliation-gate.py` 的 write-free 不变量，并可能在合并决策前关闭平台 issue，语义不可回滚。

### Option D：放宽/绕过门禁（WARN 替代 block）

否决。违反项目硬约束，且把事实类 drift 伪装成已解决。

## Decision: A + B（两缺口都补，判定逻辑不变）

- 选择 A+B：上游补归属、下游补指路，二者共用同一条正向命令 `freely issue-sync promote-finalize <raw_id>`。
- 明确不做：不新增 reconcile 合并命令；不在 `pr-create-guarded` 内自动修复；不改 `ok/decision`、不改 fail-closed、不改平台写通道。
- 强度不降：`content_diverged` 仍 block；仅新增 `suggested_command` 与文档步骤。

## Candidate

- candidate_id: C-20261206T064906Z-A
- status: needs_research（待独立 acceptance review 后 promote）
- milestone: M-20261206T064906Z-A
