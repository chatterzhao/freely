---
b1_id: B1-20261129T083825Z
phase_state: completed
source_raw: raw-20261129T083825Z
source_url: https://github.com/chatterzhao/freely/issues/4772
produced_candidate: C-20261129T083825Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — manual review 不应消耗 ACP 轮次预算

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 轮次门禁 `ROUND` / `MAX_ROUNDS` / `review-session.env` → `docs/system/workspace/scripts/worktree/pr-review-guarded:30,511-548,670`。
  - manual 分支 `manual_required` / `ACP 不可用` → `pr-review-guarded:474-480,792-793`。
  - ACP 判定 `_acp_available` → `pr-review-guarded:325-348,408-480`。
  - 历史同类 raw → raw-20261129T081728Z（已不在 open/materialized），`.workbuddy/memory/2026-11-29.md`。
- 怀疑多份文档: 是——「ACP 轮次预算设计」与「manual 分支实现」对轮次归属不一致。
- 三类分层表:
  - 当前生效实现: `pr-review-guarded:511-548`（manual fallback 内无条件递增/检查 ROUND）、`:670`（无条件写会话文件）。
  - 历史局部文档: raw-20261129T081728Z 已被关闭，但其源缺陷仍在 develop（仅背景）。
  - 当前权威恢复点: 本轮 raw-20261129T083825Z 报告 + 脚本控制流（ACP 判定在 325-480）。
- 矛盾清单: 设计说「ACP round accounting 只对独立 ACP reviewer」，实现却在 ACP 判定之后的 manual fallback 里无条件递增并写 ROUND。
- 二元决策: 继续（方向：轮次递增与 MAX_ROUNDS 检查仅在 `_acp_available==1` 时生效；manual 模式不写 review-session.env；补抽取块行为测试）。

### 外部锚点（引用原文，至少两类）:
- 设计文档/契约: issue「ACP round accounting and MAX_ROUNDS escalation apply only when an independent ACP reviewer actually runs」。
- 缺陷源码: `pr-review-guarded:520-525`「Review round: ... / if [[ "$_review_round" -gt "$MAX_ROUNDS" ]] ... exit 2」——manual fallback 内无条件。
- 既有实现: `pr-review-guarded:474-480`「[INFO] ACP 不可用 ...」分支；`:792`「elif [[ "$_review_verdict" == "manual_required" ]]」。
- 既有测试范式: 抽取块 + stub（参照 test-wt-close-dryrun-safety.py / 本轮其它回归）。
- 判定（五选一）: **实现偏差**——轮次账户放在 manual 判定之前，与设计归属不符。
- 与既有断言的冲突: 无。修复保持 ACP 达到 MAX_ROUNDS 时仍 exit 2。
- 影响面: `pr-review-guarded` 轮次递增/MAX_ROUNDS 门禁/会话文件写入；新增回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（review 门禁正确性）。
- Q2 职责边界: ACP review 会话拥有轮次预算；manual review 不应触碰该会话状态。
- Q3 结构性冲突: 无。按字面 manual 不计轮次不会产生反设计。
- Q4 门禁失配: 现门禁把「manual 调用次数」当「ACP 轮次」，与维度不符；修复只在 ACP 运行才计轮次。

## Input
- raw issue `raw-20261129T083825Z`（GitHub #4772），kind=fix。
- 现象：owner-lane 无 delegated reviewer 时 pr-review-guarded 回退 manual_required，但 ROUND 仍递增、MAX_ROUNDS 在 manual 前生效，第 4 次调用 exit 2 无解。

## Problem
`pr-review-guarded` 的 manual fallback 段无条件递增 `_review_round`、执行 MAX_ROUNDS 门禁并在末尾写 `review-session.env`，导致 manual review 消耗 ACP 轮次预算并被人工阻断。

## Brainstorm
### Option A: 仅当 `_acp_available==1` 时递增/检查 ROUND；manual 不写会话文件
- 优点：精准对应设计归属；ACP 仍保留 MAX_ROUNDS 升级；manual 可反复，仍能读取既有 verdict。
### Option B: 完全移除 ROUND 门禁
- 缺点：丢失 ACP 分歧升级保护。
### Option C: manual 用独立计数器
- 缺点：引入第二套预算，复杂度高。

## Decision: Option A
- 理由：最小且与「ACP round accounting」语义一致；保留 ACP 升级路径；manual 不动会话状态。

## Candidate
- candidate_id: C-20261129T083825Z-A
- status: promoted
- milestone: M-20261129T083825Z-A
- design_verdict: 实现偏差
