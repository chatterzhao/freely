---
b1_id: B1-20260720T034538Z
phase_state: dropped
source_raw: raw-20260720T034538Z
source_url: https://github.com/chatterzhao/freely/issues/4044
produced_candidate: ''
created_at: 2026-11-26
---

# B1_IBM（dropped 判定）: worker launch verification too strict for B1

> 规范判定见 `docs/B1-docs/raw-20260717T121710Z/brainstorms.md`（同簇 #3977 / #4044 / #4049）。
> 本 issue 与 #3977/#4049 同根因、同修复覆盖者，无独立诉求 → **dropped**。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表: 症状字段 `VERIFICATION_METADATA_PRESENT` / `manager_worker_launch_verification_blocked`（`runtime/freely:12314-12390,18502-18508`）；机制 `a2a-exit --role worker` / `launch_worker_from_manager_prompt_if_needed`（`runtime/freely:13419-13500`）；覆盖者 `raw-20260621T090002Z` / #3210（`docs/B1-docs/raw-20260621T090002Z/issue.md`）。
- 怀疑多份文档: 是——07 月原始报告 vs 当前 runtime 实现 vs 已合并覆盖者，只读 raw 会误判。
- 三类分层表: 当前实现 `runtime/freely:13458-13472`（warn + continue）；历史报告本 issue（仅背景）；权威恢复点 #3210 + `dc05ec9da` + `7fd1c9f47`（当前真相）。
- 矛盾清单: raw 称「12 字段全空导致全部 block」；当前代码零元数据不进入 block 分支。以当前实现为准。
- 二元决策: **dropped**——覆盖者 `raw-20260621T090002Z`（#3210，absorbed/closed，merge `0cb64a54c`）+ `dc05ec9da`（merge `e57ff1880`）。

### 外部锚点（引用原文）

- 覆盖者 issue: `docs/B1-docs/raw-20260621T090002Z/issue.md`「所有 a2a-exit 委派的 worker 全部被 verification_blocked 拦截，无一启动」。
- 源码注释: `runtime/freely:13472`「Continue with launch — don't block on incomplete metadata」；`:11507-11508`「Full 12-field verification is enforced at merge gate for test-pre-merge family」。
- 覆盖 commit: `dc05ec9da`「warn + chat-inbox feedback + continue launch for incomplete metadata, instead of blocking with return 1」。

- 判定: 实现偏差 → 已被覆盖（本轮不改门禁/契约）。
- 与既有断言的冲突: 无（未删除/修改任何 fail-closed 断言）。
- 影响面: 仅本 raw 治理状态。

## 0.1 全局适配四问

- Q1 类别: 治理元数据修复；Q2 职责边界: runtime/merge gate 拥有判定权，本轮不接管；Q3 结构性冲突: 按字面「设默认值」会造第二套语义，否决；Q4 门禁失配: 本轮不放宽、不绕过。

## Decision: dropped（同簇规范判定）

- 本 issue 的「B1 预研任务跳过 verification metadata 检查或设默认值」诉求，已由 #3210 的修复实现为「launch/rebind 阶段不阻断 + 12 字段只在 test-pre-merge merge gate 强制」，无需另写实现。
- 不新增 candidate / milestone，不占独立 PR（依据 `.freely/goal-arch-debt.md:1655`）。
