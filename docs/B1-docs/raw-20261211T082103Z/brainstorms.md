---
b1_id: B1-20261211T082103Z
phase_state: completed
source_raw: raw-20261211T082103Z
source_url: https://github.com/chatterzhao/freely/issues/5423
produced_candidate: C-20261211T082103Z-A
created_at: 2026-12-11
---

# B1_IBM: pr-merge 在无本地工位时静默跳过门禁

> 结论：**继续**，单一 candidate `C-20261211T082103Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - `freely_wt_assert_dev_test_consistent` / `freely_wt_assert_raw_reconciled_readonly` → `worktree/pr-merge-guarded:1005-1019`
  - `_attest_test_evidence_equivalent` / `test-gate` → `worktree/pr-merge-guarded:646-653,806-824`
  - `_wt_path="$PWD"` / 工位缺失回落 → `worktree/pr-merge-guarded:730`
  - raw key `raw-20261211T082103Z` → `docs/B1-docs/raw-20261211T082103Z/issue.md`
- 怀疑多份文档: 是——「门禁实现」「test 工位证据链」「未来 merge lane 交接」三类，不可只读其一。
- 三类分层表:
  - 当前生效实现: `pr-merge-guarded` 的两处 `if [[ -n ... ]]` 条件包裹（权重：现状，已直读确认）
  - 历史局部文档: `raw-20261208T152157Z` 的 merge lane 纯函数（权重：背景，未接入调用链）
  - 当前权威恢复点: `_attest_test_evidence_equivalent` 自身 fail-closed（权重：真源——函数正确，缺调用方）
- 矛盾清单: raw 报告「静默跳过」与源码一致——两处条件块均无 `else`/无告警；不存在已实现的 fail-closed 兜底。
- 二元决策: **继续**。证据：无本地工位时（换设备/接手 PR/工位清理/未来 merge lane），develop 在零测试证据、零一致性、零 raw 对账下被推进；receipt 显示正常。这与门禁 fail-closed 设计原则直接冲突，属真实安全缺口。
### 外部锚点（引用原文，至少两类）:
  - 门禁实现源码: `pr-merge-guarded:1005-1019`「if [[ -n "$_src_wt" && -f ... ]]」（一致性/对账被条件包裹）
  - 证据链源码: `pr-merge-guarded:806-824`「if [[ -n "$_test_wt" && -d "$_test_wt" ]]」（证据承接被条件包裹）
  - 既有验收测试: `docs/system/workspace/scripts/tests/test-pr-merge-evidence-fail-closed.py`（同型 fail-closed 验收风格）
  - raw 报告: `docs/B1-docs/raw-20261211T082103Z/issue.md`「换设备、接手他人 PR、工位已清理……都会在没有任何测试证据……下把代码合进 develop」
- 判定（五选一）: bug（门禁在无工位路径上静默失效）
- 与既有断言的冲突: 无——没有任何设计断言允许「工位缺失=跳过门禁」。
- 影响面: `pr-merge-guarded` 的合并前置校验；所有无本地 dev/test 工位的合并路径。

## 0.1 全局适配反思（四问）
- Q1 类别: 治理能力（合并门禁 fail-closed）+ 安全修复。
- Q2 职责边界: pr-merge-guarded 拥有「能否合并」的最终判定；工位重建/接手属于独立交接能力（raw-20261211T082416Z / T055438Z），本 raw 不实现。
- Q3 结构性冲突: 未来 merge lane 确需无工位合并，但不能靠「工位恰好不在」绕过 → 默认 fail-closed，接手能力另起 raw 显式重建工位后再合并。
- Q4 门禁失配: 现有门禁只在工位存在时校验；补一条统一前置断言，不新增 bypass 通道。

## Input
来源 raw-20261211T082103Z（github #5423 / gitee 副本，P1）。报告：`pr-merge-guarded` 的三道门禁在「本地工位不存在」时被静默跳过。

## Problem
`pr-merge-guarded` 中 dev↔test 一致性 + raw 对账（`:1005-1019`）只在源工位存在时执行；测试证据承接（`:806-824`）只在测试工位存在且 issue-sync 产生提交时执行。两处均无 `else` 告警。工位缺失时 `_wt_path` 回落 `$PWD`（`:730`），合并照常推进且 receipt 显示正常，形成最弱合并路径。

## Brainstorm
### Option A（采用）: 在 pr-merge 主流程加统一前置 fail-closed 断言
按 source branch 的 raw-key 查 dev/test 工位；任一缺失即退出 1 并给出可执行恢复动作（重建工位 + 重跑 test-gate）。一处覆盖全部静默跳过路径，不改既有门禁函数。
- 代价: 无本地工位的合并被拦下——这正是期望行为；接手能力另起 raw。
### Option B（否决）: 只在两处 `if` 各加 `else` 告警
- 否决理由: 测试证据承接只在 issue-sync 有提交时触发；无提交时仍无校验，覆盖不全。
### Option C（否决）: 引入 `--no-worktree` 显式开关
- 否决理由: 边界禁止新增 bypass 通道；且交接能力尚未就绪，开开关等于开后门。

## Decision
采用 Option A。单一 candidate `C-20261211T082103Z-A`，默认保持 fail-closed，不引入任何 bypass。

## Candidate
见 `candidates.md`。

## References
- docs/system/workspace/scripts/worktree/pr-merge-guarded:646-653,730,806-824,1005-1019
- docs/system/workspace/scripts/tests/test-pr-merge-evidence-fail-closed.py
- docs/B1-docs/raw-20261211T082103Z/issue.md
