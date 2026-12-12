---
b1_id: B1-20261210T083051Z
phase_state: completed
source_raw: raw-20261210T083051Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1WLU
produced_candidate: ''
created_at: 2026-12-12
---

# B1_IBM: init 平台探测 GitHub 误报（dropped — 已被两个 open issue 覆盖）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表：`init 平台探测` / `ssh -T` / `StrictHostKeyChecking` / `IL037W` / `IL067X` → `docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/dry-run.json`, `freely:21428-21449`
- 怀疑多份文档：是——初版 issue、复核结论、两个 owner issue 并存。
- 三类分层表：当前实现 `freely:21428-21449`；权威覆盖者 `IL037W`/`IL067X`（OPEN）；历史局部 `raw-20261208T163522Z`（GH #5163）。
- 矛盾清单：本 raw 初版低估误报确定性；与 IL037W/IL067X 是同一 claim。
- 二元决策：**dropped**——同一 claim 已由 Gitee IL037W（`https://gitee.com/zhaoquan/freely/issues/IL037W`）与 IL067X（多传输探测）覆盖，两者均 OPEN 且尚未 absorbed。

### 平台 open issue 广搜 + 多 issue 治理
- gitee/IL037W：「fix: [HTTPS+token 开头] init 平台检查只走 SSH，误报 unreachable」——完全重复。
- gitee/IL067X：「freely init 应探测多传输(SSH/HTTPS+token/gh)」——完全重复（覆盖修复方向 3）。
- 两者在 `docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/dry-run.json` 中均为 `state: OPEN`。
- 治理动作：dropped + 平台 comment 指向 owner；不新建 I-*，不重复实现。

### 外部锚点
- 设计文档：`docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/dry-run.json`「IL037W/IL067X state: OPEN」
- 门禁源码：`freely:27` `set -euo pipefail` + `freely:21432` `ssh -T ... | grep -qE ...`（pipefail 导致必然误报）
- 先例：`docs/B1-docs/raw-20261208T163522Z/issue.md:37,119`

- 判定：设计正确、实现偏差，但**已有 owner**。
- 与既有断言冲突：无（不改动实现）。
- 影响面：无（本工位不产出代码）。

## 0.1 全局适配反思（四问）
- Q1: 治理元数据修复（重复 issue 收敛）
- Q2: 与 IL037W/IL067X 共享职责；最终判定归 owner issue
- Q3: 无结构性冲突
- Q4: 无门禁失配

## Input / Problem / Decision
- Input: raw-20261210T083051Z（P2，复核后确认 duplicate-of）。
- Problem: 同一 init 平台探测误报问题已由 IL037W/IL067X 承接。
- Decision: dropped，证据留双平台，等待 owner issue 收口。
