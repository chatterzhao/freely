---
b1_id: B1-20261201T094858Z
phase_state: completed
source_raw: raw-20261201T094858Z
source_url: https://github.com/chatterzhao/freely/issues/4802
produced_candidate: C-20261201T094858Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — wt-close 读取派生目录而非真实工位路径（带后缀工位无法收口）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 机制名 `_resolve_worktree_path` / `wt_path` → `docs/system/workspace/scripts/worktree/wt-close:183,585`（git worktree list 真源解析）。
  - 字段名 `PROJECT_WORKTREE_PATH` / `ISSUES_DIR` → `wt-close:565-573`（由 branch 反推）、下游 Phase 0/1 读取（`$_raw_file`、`issue_file`）。
  - 反推函数 `freely_wt_dir_name_for_branch` → `wt-close:529-531,568`（二次来源）。
  - 后缀目录形态 `<branch>-<8hex>` → wt-create 冲突后缀命名（如 `...-c57cfac2`）。
  - 测试范式 `test-wt-close-dryrun-safety.py`（抽取块 + stub git 的行为测试）。
- 怀疑多份文档: 是——「真实工位路径（git worktree list）」与「按分支名反推的目录名」是两个来源，冲突时后者覆盖前者。
- 三类分层表:
  - 当前生效实现: `wt-close` 的 `_resolve_worktree_path`（权威）+ `PROJECT_WORKTREE_PATH` 反推赋值（缺陷来源）。
  - 历史局部文档: issue 正文引用 `wt-close:529-531`，行号可能随重构漂移，仅背景。
  - 当前权威恢复点: `git worktree list --porcelain` 输出的真实路径；issue 报告的可复现现场。
- 矛盾清单: `_resolve_worktree_path`（545/585）与 `freely_wt_dir_name_for_branch`（529/568）对同一工位给出不同路径；当工位目录带唯一性后缀时二者不一致，下游读到不存在路径 → `missing_local` / fail-open。
- 二元决策: 继续（方向：解析成功后统一以 `$wt_path` 为 PROJECT_WORKTREE_PATH / ISSUES_DIR 真源，仅在解析失败时回退推导；加抽取块行为回归测试）。

### 外部锚点（引用原文，至少两类）:
- 门禁源码/理由: `wt-close:585`「wt_path="$(_resolve_worktree_path "$branch" || true)"」——真实路径已解析；`_resolve_worktree_path`（183）基于 `git worktree list --porcelain`（权威）。
- 缺陷源码: `wt-close:566-573`「_wt_dir="$(freely_wt_dir_name_for_branch "$branch")" ; PROJECT_WORKTREE_PATH=... ; ISSUES_DIR="$PROJECT_WORKTREE_PATH/docs/B1-docs"」——反推目录名覆盖真实路径。
- 既有测试范式: `tests/test-wt-close-dryrun-safety.py`「extracts the real Phase 6b block ... runs it with DRY_RUN ... asserts no destructive verb」——抽取块行为测试可复用。
- 判定（五选一，必须给证据）: **实现偏差**——已有正确解析（wt_path），但下游改用反推目录名；不是设计缺失。
- 与既有断言的冲突: 无。修复让下游使用已解析的真实路径，符合「路径存在即可读」的既有假设。
- 影响面: `wt-close` Phase 0/1/phase_state 读取路径；新增回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（worktree 生命周期收口路径正确性）。
- Q2 职责边界: git worktree list（`_resolve_worktree_path`）拥有「工位真实路径」最终判定；`freely_wt_dir_name_for_branch` 只应作解析失败时的回退推导。
- Q3 结构性冲突: 无。统一真源即可，不引入反设计。
- Q4 门禁失配: 现有 fail-open（路径不存在时静默跳过 Phase 0/1）与本轮「必须从真实路径读取并 fail-closed」维度不一致；修复后路径恒为真实，读取失败即暴露。

## Input
- raw issue `raw-20261201T094858Z`（GitHub #4802），kind=fix，severity=P1。
- 现象：带后缀工位（如 `fix-raw-...-c57cfac2`）执行 wt-close 时，对账读取无后缀目录 → `missing_local` → `raw replicas are inconsistent after merge` 阻断收口；Phase 0/1 因路径不存在静默跳过（fail-open）。

## Problem
wt-close 在 `_resolve_worktree_path` 已正确解析真实工位路径的情况下，仍用 `freely_wt_dir_name_for_branch` 反推的目录名覆盖 `PROJECT_WORKTREE_PATH`/`ISSUES_DIR`，导致带后缀工位读到不存在的路径。

## Brainstorm
### Option A: 解析成功后用 `$wt_path` 统一覆盖 PROJECT_WORKTREE_PATH / ISSUES_DIR；解析失败才用反推目录名
- 优点：改动小、真源唯一、下游全部读到真实路径；保留 force/platform-only 回退。
- 缺点：需在 resolve 后显式覆盖，注意顺序。
### Option B: 修改 `freely_wt_dir_name_for_branch` 使其感知后缀
- 缺点：反推永远不如 git worktree list 权威；且后缀不规则。
### Option C: 在 Phase 0/1 各自重新解析
- 缺点：重复解析、易漂移。

## Decision: Option A
- 理由：git worktree list 是路径真源；解析成功后覆盖两个变量，最小且彻底；Option B/C 均为反推/重复真源，不采纳。

## Candidate
- candidate_id: C-20261201T094858Z-A
- status: promoted
- milestone: M-20261201T094858Z-A
- design_verdict: 实现偏差
