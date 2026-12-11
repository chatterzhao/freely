---
b1_id: B1-20261210T125009Z
phase_state: completed
source_raw: raw-20261210T125009Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1Z2T
produced_candidate: C-20261210T125009Z-A
created_at: 2026-12-10
---

# Brainstorms — raw-20261210T125009Z

> 结论：**继续**，单一 candidate `C-20261210T125009Z-A`（合并门禁 PR 判定改为平台无关）。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 `docs/`、`bin/`、`.freely/`）：
- `no open PR found` / `gh pr list` → `docs/system/workspace/scripts/worktree/pr-merge-guarded:915-921`（唯一 PR 判定）。
- `FREELY_PRIMARY_PLATFORM` / intake → `docs/system/workspace/scripts/sync/platform_roles.py`、`contracts/config/schema.yaml`。
- `find_prs_by_raw_key` / `existing_pr_gate` → `docs/system/workspace/scripts/sync/platform-adapter.py:2698-2765`（已有多平台 PR 读取真源）。
- `gitee PR` / `existing_pr` → `docs/B2-docs/runtime/scan/raw-20261210T105100Z`、`docs/system/workspace/scripts/sync/pr_lifecycle.py`。

怀疑多份文档：是。PR 查询有 GitHub CLI 直连与 platform-adapter 两条路径，合并门禁却只用了前者；不能只读一份即下结论。

三类分层表：
- 当前生效实现：`pr-merge-guarded` 的 `gh pr list` 唯一判定（权重：现状，缺陷所在）。
- 权威契约：`platform_roles.py` 的 primary/intake 语义 + `platform-adapter.py` 的 `find_prs_by_raw_key`（权重：多平台真源）。
- 当前环境事实：本项目已配置 `FREELY_PRIMARY_PLATFORM=gitee`、`FREELY_INTAKE_PLATFORMS=github`，Gitee PR #326 存在但合并被拦（权重：实测证据）。

矛盾清单：合并门禁只认 GitHub PR，与「gitee 为主仓、github 仅 intake」的仓库角色配置冲突；同一合法 Gitee PR 在主仓场景下被误判为无 PR。

二元决策：**继续**。证据：Gitee IL1Z2T（https://gitee.com/zhaoquan/freely/issues/IL1Z2T）、GitHub #5336；实测 `pr-merge-guarded` 在仅 Gitee PR 时报 `no open PR found`。

平台 open issue 广搜：两个平台同一 claim，Gitee 为 owner；未被其他 issue 覆盖，继续。

### 外部锚点（引用原文，至少两类）

- 权威契约：`platform_roles.py`「primary - authoritative for issue facts, claiming, code push, PR, merge；intake - issue entry only, NEVER a fact source」。
- 既有同类实现：`platform-adapter.py::_list_prs_for_handler()` 同时支持 github/gitee 的 PR 列表，且 `find_prs_by_raw_key()` 以「读失败记 debt，不当作无 PR」为原则。
- 当前实现：`pr-merge-guarded`「`gh pr list --head "$source_branch" --state OPEN --json number -q '.[0].number'`」——唯一判据。
- 实测表现状：仅配置 gitee remote 时 `[MERGE-GUARD] no open PR found.`；补 GitHub PR 后同一命令通过。

### 判定（五选一）

- **实现偏差**（合并门禁的 PR 判定未跟随已落地的平台角色抽象，硬编码 GitHub 单一平台）。不是设计错误（角色契约明确），不是能力缺失（adapter 已有多平台 PR 查询）。

### 与既有断言的冲突

- 无。改为复用 platform-adapter 的多平台查询并保留 GitHub 回退，不削弱任何 gate；读失败仍 fail-closed。

### 影响面

- `docs/system/workspace/scripts/sync/platform-adapter.py`（新增 `pr_open_check` + CLI）。
- `docs/system/workspace/scripts/worktree/pr-merge-guarded`（PR gate 改用 adapter）。
- 新增单测：`docs/system/workspace/scripts/tests/test-pr-merge-gitee-gate.py` + `unit/t-pr-merge-gitee-gate-01.sh`。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（门禁平台判据与仓库角色对齐）。
- Q2 职责边界：PR 查询归 platform-adapter；pr-merge-guarded 只消费结果，不重造平台 I/O。
- Q3 结构性冲突：无反设计；不要求新增工位或额外 IBM 流程。
- Q4 门禁失配：原门禁测「GitHub 是否有 PR」，新门禁测「配置平台是否有 OPEN PR」，与 primary/intake 契约一致，不是放宽。

## Input

- raw issue `raw-20261210T125009Z`，Gitee IL1Z2T / GitHub #5336，severity P2。
- 本机配置：primary=gitee、intake=github；dogfood-freely（gitee）可作实测载体。

## Problem

`pr-merge-guarded` 的 PR gate 只用 `gh pr list` 查询 GitHub。对 gitee-first 项目（或无 github remote 的项目），即使主仓 Gitee 已有 OPEN PR，也会被误判为「无 PR」，合并被硬拦；用户被迫创建重复 GitHub PR 才能继续。

## Brainstorm

### Option A（采用）：复用 platform-adapter 的多平台 PR 查询

- 新增 `pr_open_check(branch, platforms=None, lister=None)`：按 primary 优先、其余配置平台兜底，查 OPEN PR 且 head_ref 精确匹配 branch；返回 found/matches/health/error。
- `pr-merge-guarded` 调用 adapter CLI `pr-open-check`，保留 gh 作为回退（兼容未配置 adapter 的场景）。
- 优点：单一真源、平台无关、可注入 lister 做单测、读失败 fail-closed。
- 缺点：需同步 bin projection。

### Option B（否决）：在 bash 里直接调 gitee API

- 缺点：复制平台 I/O，违背 adapter 单一真源，跨平台契约风险。

### Option C（否决）：跳过 PR gate

- 缺点：放宽门禁，违反 CONSTITUTION，禁止。

## Decision: Option A

理由：platform-adapter 已是 PR 事实读取的唯一权威；让门禁消费它的结果，既修 gitee-first 误拦，又不引入第二套平台语义。

## Candidate

- candidate_id: C-20261210T125009Z-A
- status: promoted
- milestone: M-20261210T125009Z-A
