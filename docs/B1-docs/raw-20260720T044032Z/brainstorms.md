---
b1_id: B1-20260720T044032Z
phase_state: dropped
source_raw: raw-20260720T044032Z
source_url: https://github.com/chatterzhao/freely/issues/4049
produced_candidate: ''
created_at: 2026-11-26
---

# B1_IBM（dropped 判定）: worker supervisor blocked by verification contract

> 规范判定见 `docs/B1-docs/raw-20260717T121710Z/brainstorms.md`（同簇 #3977 / #4044 / #4049）。
> 本 issue 与 #3977/#4044 同根因、同修复覆盖者，无独立诉求 → **dropped**。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表: `manager_worker_launch_verification_blocked` / `METADATA_PRESENT=false`（`runtime/freely:18502-18508`、`12363-12390`）；`recover_expected_running_workcells` / `write_worker_verification_contract_file`（`runtime/freely:18486-18511,12314-12361`）；覆盖者 #3210 / `raw-20260621T090002Z`（`docs/B1-docs/raw-20260621T090002Z/issue.md`）。
- 怀疑多份文档: 是——raw 建议「恢复路径跳过 contract」与当前刻意 fail-closed 的反断言测试冲突，必须交叉核对。
- 三类分层表: 当前实现 launch/rebind warn+continue（`freely:11494-11509,13458-13472`）+ recovery 刻意 fail-closed（`freely:18502-18508`）；历史报告本 issue（仅背景）；权威恢复点 #3210 + `dc05ec9da` + `7fd1c9f47`（当前真相）。
- 矛盾清单: 本 issue 的「closeout worker 跳过 contract 检查」会削弱门禁；而同根因已由更优方案覆盖——launch 阶段不阻断、12 字段只在 merge gate 强制。
- 二元决策: **dropped**。覆盖者 `raw-20260621T090002Z`（#3210，merge `0cb64a54c` / `7fd1c9f47`）+ `dc05ec9da`（merge `e57ff1880`）。

### 外部锚点（引用原文）

- 覆盖者 issue: `docs/B1-docs/raw-20260621T090002Z/issue.md`「verification gate 是为 test-pre-merge family 设计的……但 gate 没有区分 worktree 类型」。
- 既有验收测试（刻意保留）: `docs/system/workspace/scripts/tests/test-freely-manager-runtime-recovery-blocks-without-verification-contract`——恢复路径 fail-closed 是设计，不是 bug。
- 源码注释: `runtime/freely:11507-11508`「Full 12-field verification is enforced at merge gate for test-pre-merge family」。
- 覆盖 commit: `7fd1c9f47`「all workers ... fail on cycle 2 (Path A, rebind) — accumulating zombie submitted tasks. Fix: Path A now matches Path B」。

- 判定: 实现偏差 → 已被覆盖；**不**按 raw 字面改门禁（L0.3 四段举证不成立：无「当初设计错误」证据）。
- 与既有断言的冲突: 若实现会与 recovery fail-closed 测试冲突；dropped 后零冲突。
- 影响面: 仅本 raw 治理状态。

## 0.1 全局适配四问

- Q1 类别: 治理元数据修复；Q2: runtime/merge gate 拥有判定权；Q3: 按字面实现会造成「同 contract 两套判定」反设计；Q4: 不改判据模型、不放宽门禁。

## Decision: dropped（同簇规范判定）

- 「supervisor recovery 写 blocked」仅发生在完全没有 launchable contract 的恢复场景（刻意 fail-closed）；常规 B1/closeout worker 的启动阻断已由 #3210 修复解决。
- 不新增 candidate / milestone，不占独立 PR。
