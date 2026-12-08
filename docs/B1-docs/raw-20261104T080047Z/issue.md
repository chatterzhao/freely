---
schema_version: '1'
local_id: raw-20261104T080047Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080047Z-A
platform_ids:
  gitee:
    issue_id: IKSWB5
    url: https://gitee.com/zhaoquan/freely/issues/IKSWB5
    synced_at: ''
  github:
    issue_id: '4169'
    url: https://github.com/chatterzhao/freely/issues/4169
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/docs/entry-doc/raw-20261104T080047Z/issues/I-20261104T080047Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-04T08:00:47Z'
updated_at: '2026-12-08T22:58:03+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261104T080047Z-A
source_candidate: ''
completed_at: '2026-12-08T15:10:00Z'
closeout_note: ''
---

# docs: 收敛入口文档链路，减少首跳阅读量

## 根因
新 agent 的首跳需要读大量文档才能确定该做什么：README 引用 18+ 文档，完整流程串联多份规格，关键决策分散。

## 证据
- `README.md` 引用 18+ 文档。
- 治理文档合计：CONSTITUTION 354 行、LAWS 618 行、PROJECT_INTENT 226 行、AGENTS 267 行。
- 能力文档另有 8 份，合计约 1,500 行。
- 首跳路径需要同时理解 branch/worktree、IBM 两阶段、三 loop、门禁四类规则。

## 影响
- 首跳 token 成本高，agent 容易漏读关键约束。
- 文档越多，越难判断哪份是当前真源。
- 新人上手时间长。

## 修复方案
1. 建单一「首跳入口」：只回答四件事——现在在哪、下一步做什么、必须遵守哪三条硬约束、去哪里查细节。
2. 其余文档标注层级（L0 治理/L1 能力/L2 执行），入口只链接 L0 与当前任务相关的 L1。
3. 为常见任务（修 bug、做 feature、发版）各写一条 10 行以内的命令序列。
4. 加链接检查：入口引用的文档必须存在且未被标记废弃。

## 验收标准
- GREEN：存在单一首跳入口，≤80 行，覆盖四件事。
- GREEN：常见任务有 ≤10 行的命令序列，可直接复制执行。
- GREEN：入口链接全部有效，无废弃文档。
- GREEN：新 agent 按入口执行可在 3 次工具调用内确定下一步。
