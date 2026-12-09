---
b1_id: B1-20261209T060938Z
phase_state: completed
source_raw: raw-20261209T060938Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1L8T
produced_candidate: absorbed
created_at: 2026-12-09
---

# B1_IBM: doing 认领按 session 判归属（absorbed）

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表：机制名 `doing` / `release_doing` / `wt-claim-decision` → `scripts/sync/platform-adapter.py:1678-1805`；字段名 `session` / `human_authorized` → 同上；命令名 `doing-handoff` / `release-doing` → `bin/freely-doing`；raw key `20261209T060938Z` → 本 issue；相关 key `20261209T104357Z` → `docs/B1-docs/raw-20261209T104357Z/issue.md`、`docs/B2-docs/platform/doing-claims/raw-20261209T104357Z/issues/I-20261209T104357Z-A.md`。
- 怀疑多份文档：是——同一「doing 归属判定」诉求出现两条 raw（20261209T060938Z 与 20261209T104357Z），不能只读一份。
- 三类分层表：当前生效实现 `platform-adapter.py`（claim_ownership_decision / release_doing / wait-claim-decision，已合入 develop）；历史局部 本 raw 原始诉求（背景）；权威恢复点 `raw-20261209T104357Z` 的 B1/B2/I-* 与已合并 PR。
- 矛盾清单：本 raw 期望与 104357Z 实现逐条一致（session 判归属、无记录阻塞、`--human-authorized --reason`、审计 takeover），二者重复。
- 二元决策：absorbed → `I-20261209T104357Z-A`；不新增 owner issue，避免双源。

### 外部锚点（引用原文，至少两类）
- 设计文档：`docs/B1-docs/raw-20261209T104357Z/issue.md`「本地无记录 → 是别人的：除非人类明确授权抢...否则不抢」。
- 既有实现：`platform-adapter.py:claim_ownership_decision`「recorded == current → same_session；undetermined → default self」；`:release_doing`「not is_self and not human_authorized → blocked」。
- 既有验收：`I-20261209T104357Z-A` 已 completed 且双平台关闭。
- 本 raw 验收：「同 session 放行；无记录/不同 session 阻塞；--human-authorized 放行并审计」——逐条被覆盖。
- 判定：**诉求已被 owner issue 覆盖**。
- 与既有断言冲突：无；本轮不改代码。
- 影响面：仅治理文档与平台关单，不放宽任何门禁。

## 0.1 全局适配反思（四问）
- Q1 类别：治理元数据（重复诉求收敛）。
- Q2 职责边界：归属判定归 `platform-adapter.py`，本轮不改。
- Q3 结构性冲突：若新开实现会产生第二套 doing 判据 → 收敛到既有 owner。
- Q4 门禁失配：无代码变更，不适用；按 absorbed 走治理收口。

## Input
`docs/B1-docs/raw-20261209T060938Z/issue.md`（Gitee IL1L8T，P2）。

## Decision: absorbed into I-20261209T104357Z-A
理由：104357Z 已实现并合并本 raw 全部验收（session 归属、未授权阻塞、人类授权 takeover、审计），双平台已关闭。本 raw 作为重复诉求吸收到该 owner，避免双源。

## Candidate
- status: absorbed
- absorbed_into: I-20261209T104357Z-A
