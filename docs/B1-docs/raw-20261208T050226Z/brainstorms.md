---
b1_id: B1-20261208T050226Z
phase_state: completed
source_raw: raw-20261208T050226Z
produced_candidate: C-20261208T050226Z-A
created_at: 2026-12-08
---
# B1_IBM: merge 前未 ff 本地 develop
## 0. 设计意图审计
关键词：develop ref / origin/develop / GATE 1 timestamp / non-fast-forward / PR 提前关闭 / 裸 freely。
分层：pr-create-guarded:30 base=develop；pr-merge-guarded do_initial_merge fetch 后不 ff；PR close 在 push 之前；:501 裸 freely。
锚点：raw issue 三连故障证据（095916Z 收口实测）、受控 push 约束（CONSTITUTION §5）。
判定：实现不完整（基线绑定本地可变 ref + 顺序错误）。
## 0.1 四问
Q1 并发合并正确性；Q2 与 develop-push/protected ref 共享，属受控同步；Q3 与「develop 只接受受控合并」一致（ff 是受控同步，不是手工改）；Q4 不引入 waiver。
## Decision: ①pr-create/merge 在 gate/merge 前把本地 develop ff 到 origin（ancestor 检查 + update-ref）；②PR 关闭移到 push 成功后；③裸 freely 改绝对路径。
## Candidate
- candidate_id: C-20261208T050226Z-A
- status: promoted
- milestone: M-20261208T050226Z-A
