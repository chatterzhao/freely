# Brainstorms — raw-20261210T052725Z
> 结论：继续，单一 candidate `C-20261210T052725Z-A`。守卫按 raw-key 存在 merge 即判定「本分支已合并」，事实错误。

## 0. 设计意图审计
### B0 前置
- `postmerge_commit_guard.py:53-55` has_merge 只看 raw-key merge 数量。
- `wt-close:937-968` post_merge_additions 只给 equivalent / extracted-into 两条路。
- 二元决策: **继续（修 bug）**。证据：实测 raw-20261104T080305Z 他人 PR#5169 合并后，本地并行分支 7 条 cherry 全 NOT-EQUIV，守卫仍判 post_merge_additions 并拦截官方引导的 --force --discard-unmerged。证伪结论：若本地 tip 含 merge 的 second parent 才属本分支被合并；否则是 foreign merge，patch-id 不可能等价。后继：fix 工位改归因 + archive 路径 → RED/GREEN → PR。
### 锚点
- commit 3a3eca930 类似归因修正先例；raw-20261209T023737Z 的官方引导与守卫冲突。
### 判定
**bug**（归因错误 + 缺可恢复路径）。
### 影响面
- postmerge_commit_guard.py、wt-close。

## 1. Brainstorm
- Option A（采用）：证明 second parent 祖先关系；foreign merge 新增场景，要求 archive ref 后可丢弃。
- Option B（否决）：放宽 equivalent 判定——掩盖真实并行实现差异。

## 2. 收敛
采用 Option A；candidate `C-20261210T052725Z-A` 进入 B2。
