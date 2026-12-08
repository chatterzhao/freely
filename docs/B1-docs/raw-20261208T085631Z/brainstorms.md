---
b1_id: B1-20261208T085631Z
phase_state: completed
source_raw: raw-20261208T085631Z
produced_candidate: C-20261208T085631Z-A
created_at: 2026-12-08
---
# B1_IBM: doing 标签保留 + 假闭环门禁
## 0. 设计意图审计
关键词广搜 + 多文档交叉：
- 期望1（Gitee doing 保留）：lib-platform.sh:103-108 `--preserve-doing`、gitee-issue.py:29-41 `preserve_doing()`、issue_create_contract.labels_for()——**已由 raw-20261208T080623Z 实现并合入**，测试 test-gitee-update-preserve-doing.py 7 ok 全绿。
- 期望4（false-closure）：cmd-promote-finalize.sh 从 frontmatter 读 promoted_children 即关单；raw_lifecycle_effects.py:20 `_primary_child()` 已有 I-* 存在性解析但 finalize 未调用——这是本 lane 的实现点。
- 期望2/3（孤儿 doing 收敛 + 审计）：wt-create 决策链 + .freely/doing-claims/，范围大，本 lane 记录为后续。
锚点：CONSTITUTION §5（受保护分支/门禁）、raw-20261125T071429Z（fail-closed 关单）、raw-20261208T080623Z（doing 保留）、raw-20261208T074051Z（closeout gate）。
- 外部锚点 URL（原文引用）：https://github.com/chatterzhao/freely/issues/5026（本 issue 平台副本）、https://gitee.com/zhaoquan/freely/issues/IL1D17；假闭环实证 https://github.com/chatterzhao/freely/issues/5006（raw 关闭但 I-* 从未物化）。
## 0.1 四问
Q1 关单真实性；Q2 与 raw_lifecycle_effects 共享 I-* 解析职责，复用 _primary_child 单一真源；Q3 无反设计；Q4 不放宽门禁（缺失 I-* 即拒）。
## Decision: 本 lane 实现期望4（promote-finalize 前验证 I-* 真实存在）；期望1 已由他人完成（仅验证）；期望2/3 记为后续。
## Candidate
- candidate_id: C-20261208T085631Z-A
- status: promoted
- milestone: M-20261208T085631Z-A
