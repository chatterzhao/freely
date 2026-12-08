---
b1_id: B1-20261206T015117Z
phase_state: completed
source_raw: raw-20261206T015117Z
source_url: https://github.com/chatterzhao/freely/issues/4856
produced_candidate: C-20261206T015117Z-A
created_at: 2026-12-06
---

# B1_IBM: fix — wt-create 部分失败重跑时正确处理 doing（失败清理 + 自身残留自恢复）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 认领/doing 机制: `claim-doing` / `release-doing` / `doing` → `docs/system/workspace/scripts/sync/platform-adapter.py:1137-1211`（`claim_doing` / `release_doing`）；`docs/system/workspace/scripts/worktree/wt-create:414-452`（认领块）。
  - 工位生命周期/失败清理: `_create_worktree` / `_init_test_worktree_state` / `git worktree remove` / `git branch -D` → `wt-create:821-822,946-1111,1221-1227`。
  - 本地状态/锁/进程存活: `process_alive` → `docs/system/workspace/scripts/runtime/freely_lock.py:40`；`.freely/run/`、`~/.freely/state`。
  - raw key: `20261206T015117Z` / `20261206T003924Z` / `20261205T084654Z`。
- 怀疑多份文档: 是——「claim_doing 函数职责」「wt-create 认领块」「wt-close 的 release 路径」三处对 doing 生命周期的描述需交叉，历史裁决（003924Z / 20261205T084654Z）不能直接当现状。
- 三类分层表:
  - 当前生效实现: `wt-create:414-452`（认领块，rc 语义已由 raw-20261206T003924Z 修复，`_claim_out=... || _claim_rc=$?`）；`platform-adapter.py:1140-1211`（claim/release）。
  - 历史局部文档: raw-20261205T084654Z（doing 标签认领设计）、raw-20261206T003924Z（set -e 吞 rc 修复）——仅背景。
  - 当前权威恢复点: 本 raw 设计 A–F（本地认领归属记录 + EXIT 清理 + pid/TTL 自恢复 + 绝不误伤）。
- 矛盾清单: `wt-create:438-443` 注释断言「doing 只是平台标签，无法区分本会话残留和他人占位」并一律要求手工 `release-doing`；本 raw 要求在**绝不误伤他人**的前提下用本地归属记录区分 self/other——两者冲突点在于「是否有本地可判定依据」，答案是补本地记录而非改平台标签语义。
- 二元决策: 继续（方向：本地认领归属记录 + 失败 EXIT 清理 + 基于 pid/TTL 的自恢复；绝不摘他人）。

### 外部锚点（引用原文，至少两类）:
- 缺陷源码: `wt-create:438-443`「如果你确定这个 doing 是自己上一次中断留下的残留（doing 只是平台标签，无法区分"本会话残留"和"他人占位"），先摘掉它再重试：... release-doing」。
- 现有实现: `platform-adapter.py:1171-1173`「if holders: return {"claimed": True, "acquired": False, "holders": holders, ...}」——只读判定后返回，自身不写。
- 现有实现: `wt-create:1069-1071 / 1077-1081 / 1096-1110` 各失败点手工 `worktree remove` / `branch -D`，**无统一 doing 释放**，散落且遗漏。
- 既有测试: `docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py`「test_claimed_rc3...refuses ... assertNotIn SENTINEL_CONTINUED；test_degraded_rc1...continues；test_acquired_rc0...continues」。
- 进程存活: `freely_lock.py:40 process_alive`（`ps -p`，MSYS pid 空间兼容）。
- 判定（五选一）: **实现未完成**——doing 认领正向路径已实现，但「失败清理 + 自身残留识别」（本 raw 目标）缺失，导致自己上一次失败打上的 doing 反过来挡自己。
- 与既有断言的冲突: 无。既有断言只约束「rc=3 且无本地归属记录 → 拒绝」；本方案仅在「本地记录证明是自身残留（pid 已死或超 TTL）」时接管，他人/其它设备持有仍拒绝，不削弱安全断言。
- 影响面: `wt-create`（认领块 + EXIT trap + 失败清理收敛）、新增 `docs/system/workspace/scripts/worktree/claim_record.py`、复用 `platform-adapter` 只读 `claim-doing`/`release-doing`、`bin/test-all` 注册新回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（worktree 生命周期 / 认领资源一致性）。
- Q2 职责边界: 平台 `doing` 标签仍是跨设备唯一真源，由 `platform-adapter` 拥有；本地归属记录只解决「同机自身残留识别」，不引入新云端真源，不替代平台 doing。
- Q3 结构性冲突: 无。不为每个文档建工位、不每次同步都走 IBM；仅在 wt-create 失败路径与重跑判定加本地记录。
- Q4 门禁失配: 现有门禁无 doing 归属维度；新增回归测试覆盖「部分失败→清理→重跑」「清理失败→重跑接管」「他人持有→拒绝」，判据用进程存活 + TTL，接入 `bin/test-all` CORE/CI_CORE，不绕过任何门禁。

## Input
- raw-20261206T015117Z（GitHub #4856 / Gitee IL0QD4），kind=fix，severity=P1。
- 现象：wt-create 已成功打 doing 后后续步骤（replica 校验 / 建 dev+test 工位 / pull raw / issue-sync create / test 初始化）失败，重跑时被自己上次的 doing 挡死。

## Problem
认领缺少失败清理兜底与自身残留识别；平台 doing 与本地状态未收敛，导致持有者本人无法安全重跑。

## Brainstorm
### Option A: 本地认领归属记录 + EXIT trap 集中清理 + pid/TTL 自恢复（本 raw 设计）
- 优点：不引入新云端真源；正常路径零额外平台往返；只接管「本机自身残留」，他人仍被挡；复用 `process_alive`。
- 缺点：需新增小模块与 EXIT trap，收敛 wt-create 多处散落 `worktree remove`。
### Option B: 只做 EXIT trap 释放 doing，不做本地记录
- 优点：改动最小。
- 缺点：进程被硬杀 / 释放失败时无记录可依，重跑仍被挡，达不到「可自恢复」验收。
### Option C: 引入 claim_id 次级标签/注释做严格所有权比对
- 优点：最强防误伤。
- 缺点：改动平台标签面，超出本 raw 边界；留作可选严格增强。

## Decision: Option A
- 理由：满足四条目标（失败清理 / 可自恢复 / 绝不误伤 / 幂等性能），且不动平台 doing 语义；Option C 作为后续可选增强，不在本 raw 落地。

## Candidate
- candidate_id: C-20261206T015117Z-A
- status: promoted
- milestone: M-20261206T015117Z-A
- next: 进入 `freely-doc-B2_IBM-execution`，物化 I-20261206T015117Z-A

## B1 执行后更新：终态 absorbed（raw-20261207T103836Z 已覆盖）

- 在按本 brainstorms 落地过程中，从平台拉取最新 develop 发现 `9b489edf6` 已合并 `I-20261207T103836Z-A`（doing-status-readonly，提交 `5dc1f8f05 feat(claim): decouple doing status query from claim writes`）。
- 该实现引入 `wt-claim-decision`（只读 doing-status → 决策：local_owned→resume 幂等放行 / holder→拒绝 / degraded→不阻塞）、`doing-status`、`doing-handoff`、`doing-abandon` 及本地认领归属记录，完整覆盖本 raw 的“只读解耦 + 同机多 session 归属 + 重跑不被自身残留挡 + 交接/放弃”。
- 因此本 raw 收敛为 **absorbed_into I-20261207T103836Z-A**；本工位原拟 `claim_record.py + EXIT trap` 属重复实现，已废弃删除，不并入 develop（避免双实现冲突）。
- 唯一未覆盖的增强点：upstream 以 resume 语义处理“重跑被挡”，未做“失败即释放 doing”的 EXIT 兜底；作为可选后续另开 candidate 评估。
