---
b1_id: B1-20261210T123126Z
phase_state: completed
source_raw: raw-20261210T123126Z
source_url: https://github.com/chatterzhao/freely/issues/5330
produced_candidate: N/A (dropped: 已被覆盖)
created_at: 2026-12-11
---

# B1_IBM: scan double-emits platform-only open issues into two stations

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（分别搜 `docs/`、`bin/`、`.freely/`）：
  - `1c_platform_only` / `1a_fresh` / `seen_keys` → `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`（唯一实现）；`docs/B1-docs/raw-20261210T105100Z/{issue,brainstorms,candidates}.md`；`docs/B2-docs/runtime/scan/raw-20261210T105100Z/...`
  - `_detect_station` / `B1_proposed` / `station` → `task-lifecycle-scan.py:163/190`；`docs/system/workspace/scripts/tests/test-task-lifecycle-scan-station-routing.py`
  - `double-emit` / `dedup` / `platform-only` → 本 raw `issue.md`；`raw-20261210T105100Z/issue.md`（同名问题已修）；`test-freely-task-source-scan-dedup.py`
- 怀疑多份文档：是。scan 实现历史上存在设计说明 `docs/system/workspace/scan-lifecycle-design.md`（仅定义阶段语义，非实现）与多份 B1 讨论；不得只读一份即下结论。
- 三类分层表：
  | 文档 | 层 | 权重 |
  |---|---|---|
  | `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`（当前 develop） | 当前生效实现 | 现状真相 |
  | `docs/system/workspace/scan-lifecycle-design.md` | 历史设计说明 | 仅背景，定义 B1/收口 station 语义 |
  | `docs/B1-docs/raw-20261210T105100Z/*` + commit `7b07cbc50` | 当前权威恢复点 | 已于 2026-12-10 完成同一修复 |
- 矛盾清单：无文档冲突。本 raw 的 1c/1a 双报与 station 误路由，与 `raw-20261210T105100Z` 的「现象/根因/修复方向」逐字同构——后者已落地为 commit `7b07cbc50` 并通过两项 AT。无「文档说已修但代码未修」的漂移。

### 平台 open issue 广搜 + 多 issue 治理

- `platform-adapter.py search-all scan` 返回本平台多条 open raw（如 #5286 等），无与「scan 双报」相同 claim 的第二条开放 issue。
- 命中同名 claim 的 `https://github.com/chatterzhao/freely/issues/5297`（raw-20261210T105100Z）已是 **CLOSED/absorbed**，不是开放重复项。
- issue 即 claim 验证：本 raw 的 claim「平台 OPEN 无本地目录的 key 被 1a/1c 双报且 1c 误标收口」→ 可证伪断言「当前 develop 的 scan 仍双报」→ **已被推翻**：在当前 develop（`46972a3d7`，含 `7b07cbc50`）直接运行 `task-lifecycle-scan.py --json`，`Counter` 为 `B1_proposed/1a_fresh=64, platform_close=3, platform_sync_batch=1, 收口/3c_agent_working_unavailable=1, i_non_terminal=1`，**无任何 `1c_platform_only` 项**，且 `B1_proposed` 与 `收口` 计数不再相等。
- 治理动作：**dropped**（诉求已被其他 issue/实现覆盖，无新 I-* owner）。覆盖者证据见下；按 B1 dropped 语义写本地记录 + 双平台关单，不做重复实现。

### 外部锚点（引用原文，≥2 类）

1. 覆盖者 issue：`docs/B1-docs/raw-20261210T105100Z/issue.md`「现象：对任一纯平台侧 OPEN 且本地无 docs 的 raw issue，freely task-source-scan 把同一个 key 上报两次…… station=收口 的 next_action 仍是 wt-create → B1 预研」——与本 raw 现象/影响逐字同构。URL：`https://github.com/chatterzhao/freely/issues/5297`。
2. 覆盖者提交：`git show 7b07cbc50` → `fix(raw-20261210T105100Z): dedup platform-open scan items and route 1c to B1_proposed`，改动 `task-lifecycle-scan.py`（1a/1c 去重的 `if rk in seen_keys or rk in all_keys: continue` + `_detect_station` 把 `1c_platform_only` 归入 `B1_proposed`）并新增两项 AT：`test-freely-task-source-scan-dedup.py`、`test-task-lifecycle-scan-station-routing.py`。
3. 当前实现原文：`task-lifecycle-scan.py:1135-1140`「raw-20261210T105100Z: the main decision-tree loop above already emits 1a_fresh for every platform key in all_keys … Skip any key already handled there to avoid double-reporting …」；`:190-193`「1c_platform_only is the same 'platform OPEN, no local docs' scenario as 1a_fresh (raw-20261210T105100Z): route it to B1_proposed」。
4. 实测验收：当前 develop 直接运行 scan 的 `Counter` 中 `B1_proposed/1a_fresh` 与 `收口/1c_platform_only` 分别为 64 与 0，双报已消除。

- 判定（五选一，附证据）：**bug（已修复）**——本 raw 报告的缺陷真实存在，但已在 `raw-20261210T105100Z` 中以更完整的方案修复并合并到 develop；本 raw 为重复立项。
- 二元决策（Decision:）：**dropped**——前提「scan 仍双报」被当前 develop 实测推翻，诉求已被 `raw-20261210T105100Z` / 提交 `7b07cbc50` 覆盖，且该覆盖者有真实 I-* owner（`I-20261210T105100Z-A`）与双平台关单。
- 与既有断言的冲突：无。dropped 不改任何门禁/契约，不降级能力；被覆盖的实现已含两项 AT，强度高于本 raw 的初步修复方向（二选一）。
- 影响面：仅本 raw 的生命周期终结（本地 B1 记录 + 双平台关闭 + doing 释放）；不改 `task-lifecycle-scan.py`、不改 station 语义、不改 Manager 派工。

## 0.1 全局适配反思（四问）

- Q1 类别：治理元数据修复（重复 raw 的终态收敛），非生命周期变更、非副本传播、非流程能力。
- Q2 职责边界：唯一 owner 是 `raw-20261210T105100Z`（已 absorb 到 `I-20261210T105100Z-A`）；本 raw 不得再开平行工位改同一文件，否则与第二套语义冲突。
- Q3 结构性冲突：无。按字面「再修一次」会要求对同一 scan 代码产生第二个 fix 分支，与覆盖者重复且可能回退其修复——属反设计，故改问题定义（dropped）而非改实现。
- Q4 门禁失配：无。closeout gate 要求 dropped 有已提交 B1 + 证据 URL，本记录满足；不绕过、不放宽任何门禁。

## Input

- `docs/B1-docs/raw-20261210T123126Z/issue.md`（本 raw，GitHub #5330 / Gitee IL1YXZ）

## Research

- 广搜证据、覆盖者锚点与实测验收见 §0。

## Decision

- dropped：覆盖者 `raw-20261210T105100Z`（#5297）已于 2026-12-10 以 commit `7b07cbc50` 完成同一修复，当前 develop 实测无 1c 双报。closeout_note 写入本地记录，`freely issue-sync close` 关双平台副本，留指向覆盖者的评论，释放 doing。
