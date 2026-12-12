---
b1_id: B1-20261211T071653Z
phase_state: completed
source_raw: raw-20261211T071653Z
source_url: https://github.com/chatterzhao/freely/issues/5385
produced_candidate: C-20261211T071653Z-A
created_at: 2026-12-12
---

# B1_IBM: wt-close tree 等价判定

> 结论：**继续**，单一 candidate `C-20261211T071653Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：postmerge_commit_guard / git cherry / tree / equivalent / NOT-EQUIV → worktree 脚本与 wt-close。
- 三类分层：设计真源 raw-20261114T065554Z（patch-id 零损失原则）；当前实现 classify()；实证 raw-20261210T100818Z（tree 一致仍 NOT-EQUIV）。
- 二元决策：**继续**。证据：https://github.com/chatterzhao/freely/issues/5385 复现步骤；本地临时仓库实测 diff 空但 commits NOT-EQUIV。
- 判定：bug（判定口径过窄，未覆盖 tree 等价的 merge 提交）。
- 影响面：并行 agent / 跨设备恢复后无法合规收口。

### 0.1 全局适配反思（四问）
- Q1 类别：worktree 收口判定；Q2 职责边界：guard 只判据不写；Q3 复用判定：复用 rev-parse ^{tree}，不新造 diff 口径；Q4 反向贡献：tree 等价判据可复用于其它零损失判定。

## 1. 根因分析
- `git cherry` 不输出 merge 提交；classify() 把 merge 一律 NOT-EQUIV，即使两端 tree 完全相同。

## 2. 方案评估
- 方案 A（选定）：tree hash 相等时不依赖 patch-id，全部提交视为等价并留证据。
- 方案 B：跳过 merge 提交不计数。否决——无法证明零损失。
- 方案 C：放宽 --discard-unmerged 的 reason。否决——绕过门禁。

## 3. 结论
继续，单一 candidate。验收：tree 等价场景 allow_discard=True；真实差异仍 False；2/2 OK。
