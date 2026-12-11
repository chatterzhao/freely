---
b1_id: B1-20261210T082432Z
phase_state: completed
source_raw: raw-20261210T082432Z
source_url: https://github.com/chatterzhao/freely/issues/5260
produced_candidate: N/A (dropped: 诉求已被 #4798 / #5118 / #5270 覆盖)
created_at: 2026-12-11
---

# B1_IBM: AF_UNIX RPC 无 Windows 回退（复盘后 dropped）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（分别搜 `docs/`、`bin/`、平台）：
  - `AF_UNIX` / `socket.AF_UNIX` → `docs/system/workspace/scripts/runtime/freely-db-cli`、`freely`、`acp-bridge.py`、`a2a_task.py`、`sse-watchdog.sh`；本 raw；GH #5270 / #4798
  - `CP-009` / 跨平台契约 → 仅本 raw 提到 CP-009；`docs/CROSS_PLATFORM_CONTRACT.md` 现有 CP-001..CP-008（无 socket 规则）
  - `tempfile.gettempdir` / `/tmp/freely-*.sock` → 本 raw；`freely_db_manager.py:87-88`；全仓 23 处硬编码
  - `listen-mode` / `A2A_LISTEN_MODE` → `docs/system/workspace/scripts/runtime/freely`、`a2a/a2a_server.py`；本 raw
  - `Windows 支持` → 本 raw；`docs/B1-docs/raw-20261201T054157Z/brainstorms.md`；`README.md:111-123`
- 怀疑多份文档：是。AF_UNIX 议题横跨「已完成的 PROJECT_ROOT 修复轮（raw-20261201T084708Z）」「本 raw 复盘」「契约缺口 issue（raw-20261210T082815Z / GH #5270）」三类文档；只读一份会把已延后项误判为新发现。
- 三类分层表：
  | 文档 | 层 | 权重 |
  |---|---|---|
  | `docs/B1-docs/raw-20261201T084708Z/issue.md:61` + `candidates.md:19-20` | 当前权威恢复点 | AF_UNIX 已显式列为 non_goal，本 raw 是「那个独立 issue」的 follow-up，不是新发现 |
  | `docs/B1-docs/raw-20261208T152209Z/issue.md`（GH #5118） | 当前权威恢复点 | init WARN 已单独跟踪 |
  | `docs/B1-docs/raw-20261210T082815Z/issue.md`（GH #5270） | 当前权威恢复点 | CP-009 / /tmp 字面量 / cross-platform-gate 缺口的真正 owner |
  | `docs/CROSS_PLATFORM_CONTRACT.md` | 当前生效契约 | 仅 CP-001..CP-008，无 socket 规则（事实，由 #5270 承接） |
- 矛盾清单：
  - 本 raw 初版「A2A server 无法启动 / init exit 0」与现状冲突：`a2a_server.py:384-394` 已实现 `--listen-mode unix|tcp|both`；init WARN 由 #5118 跟踪。初版结论已被复盘更正。
  - `README.md:111` 依赖写「macOS / Linux」与 `:117-123` Windows 章节自相矛盾；治理文档全文无 Windows 范围定义——由 #5270 的契约分层治理承接。
- 二元决策（Decision）：**dropped**。本 raw 以「新发现」形式提交，但复盘证实：(1) 核心 AF_UNIX 无回退是 raw-20261201T084708Z 逐字记录的 known-and-deferred non_goal；(2) init WARN 是 #5118 的重复；(3) 唯一新增证据（CP-009 / /tmp / 门禁缺口）由 GH #5270 承接。三部分均有覆盖者，本 raw 无独立未覆盖 owner，符合 dropped 举证责任。研究结论全文留本记录并镜像双平台。

### 平台 open issue 广搜 + 多 issue 治理

- `platform-adapter.py search-all AF_UNIX windows` 结果（两平台均 ok，无 unknown）：
  | platform | issue_id | title | state |
  |---|---|---|---|
  | github | 5260 | [RAW-20261210T082432Z] AF_UNIX RPC 无 Windows 回退 | OPEN（本 raw） |
  | github | 5270 | [RAW-20261210T082815Z] 跨平台门禁缺 Python /tmp 字面量与 AF_UNIX 规则 | OPEN（契约/门禁 owner） |
  | gitee | IL1WJ7 | [RAW-20261210T082623Z] freely auth 绕过凭据候选列表 | OPEN（不同面：Windows 凭据） |
- issue 即 claim 验证：本 raw 断言「AF_UNIX 无回退 + 契约缺失是未跟踪的新问题」→ 可证伪断言「存在未覆盖的独立 owner」→ **已被推翻**：#4798 逐字记录并标 non_goal，#5270 承接契约/门禁。
- 治理动作：本 raw **dropped**；GH #5270 继续作为契约/门禁 owner；#4798 的 non_goal 保持（不因本 raw 重启）。

### 外部锚点（引用原文，≥2 类）

1. 覆盖者 issue/设计记录：`docs/B1-docs/raw-20261201T084708Z/issue.md:61`「AttributeError: module 'socket' has no attribute 'AF_UNIX' —— 原生 Windows CPython 不提供 socket.AF_UNIX」；`candidates.md:19-20`「本轮不改 agent_working RPC 传输（AF_UNIX 需 daemon 端配套 TCP，独立 issue）」。
2. 覆盖者 issue：`docs/B1-docs/raw-20261208T152209Z/issue.md`（GH #5118）跟踪 init 把 A2A 启动失败只当 WARN。
3. 覆盖者 issue：GH #5270 / `docs/B1-docs/raw-20261210T082815Z/issue.md`「跨平台门禁缺 Python /tmp 字面量与 AF_UNIX 规则」——本 raw 新增证据的唯一真实 owner。
4. 既有实现：`a2a/a2a_server.py:384-394` 已实现 `--listen-mode unix|tcp|both`（推翻初版「A2A 无法启动」）。
5. 门禁源码：`docs/CROSS_PLATFORM_CONTRACT.md` CP-001..CP-008 无 socket 规则（事实，由 #5270 承接，本 raw 不重复修）。

- 判定（五选一，附证据）：**设计正确（Windows 支持范围尚未定义）+ 重复立项**——AF_UNIX 不可用是已知设计约束，不是本轮该修的实现 bug；契约缺口由 #5270 修复。
- 二元决策：**dropped**——诉求（作为新问题跟踪）已被 #4798/#5118/#5270 覆盖，无独立未覆盖 owner。
- 与既有断言的冲突：无。dropped 不改门禁/契约；#5270 的修复不被本 raw 重复。
- 影响面：仅本 raw 生命周期终结（本地 B1 记录 + 双平台 comment + doing 释放）；不改 6 个 runtime 脚本、不改 CROSS_PLATFORM_CONTRACT。

## 0.1 全局适配反思（四问）

- Q1 类别：治理元数据修复（重复/已延后 raw 的终态收敛）。
- Q2 职责边界：AF_UNIX 传输归 raw-20261201T084708Z 的 non_goal；契约/门禁归 raw-20261210T082815Z；init WARN 归 raw-20261208T152209Z。本 raw 无独立职责。
- Q3 结构性冲突：按字面「再实现一次 TCP 回退」会与 #5270 的契约修复产生第二套 socket 规则，且与 #4798 的 non_goal 决定冲突——反设计，故改问题定义（dropped）。
- Q4 门禁失配：closeout gate 要求 dropped 有已提交 B1 + 证据 URL，本记录满足；不绕过、不放宽门禁。

## Input

- `docs/B1-docs/raw-20261210T082432Z/issue.md`（本 raw，GH #5260 / Gitee IL1WI3，P0，初版经复盘重写）

## Problem

- 初版把「AF_UNIX 无 Windows 回退」「init WARN」当新 bug 提交；复盘确认核心是已知延后项、init 是重复、契约缺口另有 owner。

## Research

- 四文件无 OS 分支；23 处 `/tmp/freely-*.sock`；`a2a_server.py` 已支持 TCP listen mode 但 `_db_rpc` 仍 AF_UNIX（切 mode 不解锁 Windows）。
- `docs/CROSS_PLATFORM_CONTRACT.md` 无 socket 规则；README Windows 章节与依赖声明矛盾；治理文档无 Windows 范围定义。

## Brainstorm

### Option A: 本 issue 实现 TCP/named-pipe 回退 + CP-009

- 成本：6 文件传输开关 + 契约 + 门禁 + 全平台测试；与 #5270 契约 owner 重叠，与 #4798 non_goal 冲突。
- 结论：不是本 raw 该承接的独立 owner。

### Option B（采用）: dropped，证据归位到三个覆盖者

- 收益：避免第二套 socket 规则；尊重 #4798 的 non_goal 决定；研究结论以 brainstorms + 双平台 comment 持久化。
- 结论：唯一同时满足「无独立 owner」「不重复 #5270」「不推翻 #4798」的选项。

## Decision: Option B — dropped

- 理由：三部分诉求均有覆盖者（#4798 核心 non_goal、#5118 init 重复、#5270 契约/门禁 owner），无 I-* owner 需本 raw 新建。
- 不做：不实现传输回退、不改契约、不改门禁。

## Candidate

- candidate_id: C-20261210T082432Z-A
- status: dropped
- milestone: M-20261210T082432Z-A
- 覆盖者: raw-20261201T084708Z (GH #4798) / raw-20261208T152209Z (GH #5118) / raw-20261210T082815Z (GH #5270)
