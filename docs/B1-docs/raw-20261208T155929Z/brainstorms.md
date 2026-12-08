---
b1_id: B1-20261208T155929Z
phase_state: completed
source_raw: raw-20261208T155929Z
produced_candidate: C-20261208T155929Z-A
created_at: 2026-12-08
---
# B1_IBM: init 对 master 分支给最简修复
## 0. 设计意图审计
- 关键词族：不符合 freely 规范的分支名 / master / git branch -m master main。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL037I ：报错只给复杂迁移步骤，无最简修复。
- 外部锚点：issue 原文「给一条命令的最简修复」；源码错误分支逐字命中。
- 判定：实现未完成（UX）。
## Decision: 检测到 master 时先给 `git branch -m master main` 一行修复提示。
## Candidate
- candidate_id: C-20261208T155929Z-A
- status: promoted
- milestone: M-20261208T155929Z-A
