---
b1_id: B1-20261208T110554Z
phase_state: completed
source_raw: raw-20261208T110554Z
produced_candidate: C-20261208T110554Z-A
created_at: 2026-12-08
---
# B1_IBM: raw 关单与 pr-create 互为前置致合并死锁

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：`state` 投影 → `lifecycle/raw-reconciliation-gate.py:60`；`phase_state` → `lifecycle/raw_closeout_gate.py:152`；`open PR` 门槛 → `raw_closeout_gate.py:192`；`pr-create` 阶段门禁 → `worktree/pr-create-guarded:58-101`。
- 怀疑多份文档：是——phase_state 是生命周期态，platform_state 是平台镜像态，两者被混用为同一个 state 投影。
- 三类分层：当前实现（上述源码）/ 历史局部（旧 issue-sync batch 无严格 gate）/ 权威恢复点（平台 API 实际 state）。
- 矛盾清单：注释称 phase/* 是创建时快照平台不更新，但 `_local_record` 却用 phase_state 当平台 state 投影。
- 二元决策：继续——证据：https://github.com/chatterzhao/freely/issues/5036 、https://gitee.com/zhaoquan/freely/issues/IL1EFX ；证伪结论：raw-20261208T074051Z 的 closeout gate 与 pr-create replica gate 组合不存在合法顺序。

- 外部锚点：`raw_closeout_gate.py:192`「产物既不在 develop，也无指向 develop 的 open PR」；`pr-create-guarded:113`「raw replicas are inconsistent」。
- 判定：bug（字段误用导致门禁死锁）。
- 影响面：reconciliation 的 local state 投影、pr-create/pr-merge/wt-close 共用门禁。

## 0.1 四问
- Q1: 流程能力；Q2: adapter/issue-sync 拥有平台 state，reconciliation 拥有投影；Q3: 无反设计；Q4: 判据应从「phase 当 state」改为「platform_state 当 state」，不绕过门禁。

## Decision: 用 platform_state 作为本地平台 state 投影（legacy 无该字段时回退 phase_state），保留 fail-closed 与所有平台事实比较。
## Candidate
- candidate_id: C-20261208T110554Z-A
- status: promoted
- milestone: M-20261208T110554Z-A
