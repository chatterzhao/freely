---
b1_id: B1-20261130T114703Z
phase_state: completed
source_raw: raw-20261130T114703Z
produced_candidate: C-20261130T114703Z-A
created_at: 2026-11-30
---
# B1_IBM: wt-create update-ref 污染受保护 develop
## 0. 设计意图审计
- 关键词族：Syncing local develop → worktree/wt-create:1052；git update-ref refs/heads/develop → :1066；pr-merge 同类修复 → raw-20261208T095516Z。
- 三类分层：当前实现（update-ref）/ 历史局部（issue 报告反向 diff）/ 权威（checked-out 分支必须 ref+index+worktree 一致）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKZ3GJ ：远端前进后 wt-create 使主工作树出现反向 staged diff。
- 外部锚点：issue 原文「29 个文件 staged，内容恰好是合并的完整反向 diff」；pr-merge 已采用 ff-only 模式。
- 判定：bug（把非 checkout 分支的同步方式用于 checkout 的 develop）。
## 0.1 四问
Q1 生命周期变更；Q2 与 wt-create/pr-merge 共享 ref 同步，wt-create 拥有工位创建前判定；Q3 无反设计；Q4 不绕过门禁，保留 dirty preflight。
## Decision: checked-out develop 用 merge --ff-only（先 dirty preflight），否则保留 update-ref。
## Candidate
- candidate_id: C-20261130T114703Z-A
- status: promoted
- milestone: M-20261130T114703Z-A
