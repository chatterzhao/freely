---
b1_id: B1-20261208T095516Z
phase_state: completed
source_raw: raw-20261208T095516Z
produced_candidate: C-20261208T095516Z-A
created_at: 2026-12-08
---
# B1_IBM: pr-merge update-ref 假脏死循环
## 0. 设计意图审计（先于方案）
### B0 前置
- 关键词族：update-ref → `worktree/wt-create:1066`、`wt-close:1745`、`pr-merge-guarded:803`；check_branch_context → `pr-merge-guarded:755`；ff-only → 无；假脏 → raw-20261208T083630Z。
- 三类分层：当前实现（pr-merge:797-805 用 update-ref 同步 checked-out develop）/ 历史局部（wt-create/wt-close 在非 checkout 工位用 update-ref）/ 权威恢复点（CONSTITUTION §5 受保护 ref）。
- 矛盾清单：pr-merge 文件头要求 `check_branch_context "$target"`（cwd=主仓 develop），却复用了「工位里更新非 checkout develop」的 update-ref 模式。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL1DX3 、https://github.com/chatterzhao/freely/issues/5019 ；证伪：受控实验显示 checkout develop 后 update-ref 产生假 `D` 文件。
- 外部锚点：pr-merge-guarded:6-14「must run from the main repo (develop)」；wt-close:1738-1746 先 `git diff --quiet HEAD` 再 update-ref。
- 判定：bug（把非 checkout 分支同步模式误用于 checkout 分支）。
- 影响面：develop 主仓工作树状态、合并门禁稳定性。
## 0.1 四问
Q1 生命周期变更；Q2 与 wt-create/wt-close 共享 ref 同步，pr-merge 拥有主仓 develop 写前判定；Q3 无反设计；Q4 门禁测 dirty 维度，本轮修的是 ref 同步手段，不绕过门禁。
## Decision: checked-out target 用 `git merge --ff-only`，非 checkout 分支仍用 update-ref。
## Candidate
- candidate_id: C-20261208T095516Z-A
- status: promoted
- milestone: M-20261208T095516Z-A
