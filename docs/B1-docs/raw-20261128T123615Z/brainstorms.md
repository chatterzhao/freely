---
b1_id: B1-20261128T123615Z
phase_state: completed
source_raw: raw-20261128T123615Z
produced_candidate: C-20261128T123615Z-A
created_at: 2026-11-28
---
# B1_IBM: 批次③ implementation-in-bin 迁移

## 0. 设计意图审计
关键词：`implementation-in-bin` → `bin-inventory.md`；migration target → `scripts/worktree|tests|lifecycle`。
锚点：raw 正文「freely-review、git-worktree-guard → scripts/worktree/；test-pre-merge-selfhost → scripts/tests/；issue-index → scripts/lifecycle/」。批次① raw-20261113T110656Z 已合并（9d378277e）。
判定：实现缺失（4 命令仍在 bin/）。
- 二元决策：继续（把 4 命令移到 scripts/，bin/ 变 delegate wrapper，更新 projection.lock 与 bin-projections.yaml）。证据：https://gitee.com/zhaoquan/freely/issues/IKYOXT 与 https://github.com/chatterzhao/freely/issues/4761；批次①提交 9d378277e。无其它 issue 覆盖批次③。
## 0.1 四问
Q1 与批次①模式一致；Q2 不放宽门禁；Q3 无降级；Q4 无第二真源。
## Decision: 按批次①模式迁移剩余 4 命令
## Candidate
- candidate_id: C-20261128T123615Z-A
- status: promoted
- milestone: M-20261128T123615Z-A
