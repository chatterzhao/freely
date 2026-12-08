---
b1_id: B1-20261208T083630Z
phase_state: completed
source_raw: raw-20261208T083630Z
produced_candidate: C-20261208T083630Z-A
created_at: 2026-12-08
---
# B1_IBM: develop 脏状态守卫 + 原子 commit
## 0. 设计意图审计
关键词：status --porcelain / orphan staged / atomic commit / rollback / freely 封装引导 / issue-sync add。
分层：pr-merge:881 有 dirty 守卫但在 issue-sync commit 之后；:669 add+commit `|| true` 吞失败；:950 错误引导用裸 git。
锚点：AGENTS.md 速查表（禁止裸 git）、raw-20261114T033013Z（只 add touched 防 GATE 1）、AGENTS/CONSTITUTION 受保护分支约束。
- 外部锚点 URL（原文引用）：https://github.com/chatterzhao/freely/issues/5020（本 issue 平台副本）、https://gitee.com/zhaoquan/freely/issues/IL1COM；原始证据见 https://github.com/chatterzhao/freely/issues/4990 的 pr-merge 失败输出（129 staged 孤儿）。
判定：实现不完整（守卫时机错 + 非原子 + 引导违规）。
## 0.1 四问
Q1 并发合并正确性；Q2 与 issue-sync 共享，pr-merge 拥有 develop 写前判定；Q3 无反设计（既有 wt-close 已有 dirty 守卫模式）；Q4 不放宽门禁。
## Decision: ①进入时断言 develop clean；②issue-sync add/commit 失败即 reset 回滚；③错误引导改 freely 封装命令。
## Candidate
- candidate_id: C-20261208T083630Z-A
- status: promoted
- milestone: M-20261208T083630Z-A
