---
b1_id: B1-20261129T081728Z
phase_state: completed
source_raw: raw-20261129T081728Z
source_url: https://github.com/chatterzhao/freely/issues/4771
produced_candidate: none (dropped)
created_at: 2026-12-08
---

# B1_IBM: manual review 不应消耗 ACP 轮次预算

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）：
  - 机制名 `_review_round` / `MAX_ROUNDS` / `review-session.env` / `manual_required` → 命中 `docs/system/workspace/scripts/worktree/pr-review-guarded:512-551`。
  - 历史 raw key `raw-20261129T083825Z` / `raw-20261129T081728Z` → 前者已存在 `docs/B1-docs/raw-20261129T083825Z/`（phase_state=absorbed, absorbed_into=I-20261129T083825Z-A）；后者即本 issue。
  - 测试名 `test-manual-review-round-budget` / `AT-001 manual review` → 命中 `docs/system/workspace/scripts/tests/test-manual-review-round-budget.py`。
- 怀疑多份文档：是——「本 raw 描述的历史代码状态」「当前 develop 生效实现」「覆盖它的 I-20261129T083825Z-A 实现与测试」三份，本 issue 文本反映的是**修复前**的状态。
- 三类分层表：
  - 当前生效实现：`pr-review-guarded:518-529`（increment 与上限判定均 gated 在 `_acp_available == 1`），`:409-414`（manual 模式拒绝 `--verdict` override）。
  - 历史局部文档：本 raw issue 正文（描述 `:512-518` 无条件 `+1`）——已过期，不能当现状。
  - 当前权威恢复点：commit `081bbf6f6`「fix(review): manual review does not consume ACP round budget (raw-20261129T083825Z)」+ `test-manual-review-round-budget.py`（at-001/at-002 PASS）。
- 矛盾清单：本 raw 正文说「`_review_round` 无条件 +1、manual 也撞 3 轮上限」；当前代码 `:518-522` 明确注释「Manual review must not consume the ACP round budget (raw-20261129T083825Z)」且 increment 仅 ACP 分支执行，`:529` 上限也仅 ACP 分支判定 —— 本 raw 的前提已被推翻。
- 二元决策：**dropped**（诉求已被其他 issue/实现覆盖）。

### 外部锚点（引用原文，至少两类）

- 覆盖者实现：`docs/system/workspace/scripts/worktree/pr-review-guarded:518-522`「A round accounting applies only when an independent ACP reviewer actually runs. Manual review must not consume the ACP round budget (raw-20261129T083825Z).」`if [[ "$_acp_available" == "1" ]]; then _review_round=$((_review_round + 1)); fi`
- 覆盖者上限判定：`pr-review-guarded:529`「if [[ "$_acp_available" == "1" ]] && [[ "$_review_round" -gt "$MAX_ROUNDS" ]]; then」
- 覆盖者严格性保留：`pr-review-guarded:409-414` manual 模式下 `--verdict` override 仍被拒绝。
- 覆盖者测试：`docs/system/workspace/scripts/tests/test-manual-review-round-budget.py` → 实测 `PASS at-001: manual review does not advance ACP round` / `PASS at-002: ACP over-budget still escalates`。
- 覆盖者提交：`git log` → `081bbf6f6 fix(review): manual review does not consume ACP round budget (raw-20261129T083825Z)`，`eaaaf5f85 Merge branch 'fix/raw-20261129T083825Z-manual-review-round-budget' into develop`。

- 判定（五选一）：**已实现（诉求已被覆盖）**——本 raw 与 `raw-20261129T083825Z` 同题，后者已 absorbed 到 I-20261129T083825Z-A 并落地。
- 与既有断言的冲突：无。
- 影响面：不需要新实现；仅需把本 raw 作为重复项 dropped 收口，证据留双平台。

## 0.1 全局适配反思（四问）

- Q1 类别：治理元数据修复（重复 issue 收口）。
- Q2 职责边界：轮次预算逻辑唯一真源在 `pr-review-guarded`；已被 083825Z 修复，勿再造第二套。
- Q3 结构性冲突：无。
- Q4 门禁失配：无 —— dropped docs-only 由 `phase_gate.py`/`dropped_lane.py` 单一路径放行。

## Input

- raw-20261129T081728Z（GitHub #4771 / Gitee IKYR0J），P1，kind=fix。

## Problem

- 现象：manual 审查重复调用会撞 ACP 3 轮上限并硬阻断，且无 reset/adjudication 入口。

## Decision: dropped（重复项，覆盖证据见 §0）

- 理由：`raw-20261129T083825Z` 同题已实现并合并，当前 `pr-review-guarded` 已把轮次预算限定在 ACP 路径，manual 不计数不设上限，且保留 `--verdict` 严格性；`test-manual-review-round-budget.py` 覆盖并通过。本 raw 前提不再成立，重复实现只会造成冗余。
- 收口：`phase_state=dropped` + `closeout_note` 记录覆盖者；用 `freely comment` 把证据留到双平台。
