---
schema_version: '1'
local_id: raw-20261210T082432Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  github:
    issue_id: '5260'
    url: https://github.com/chatterzhao/freely/issues/5260
    synced_at: ''
  gitee:
    issue_id: IL1WI3
    url: https://gitee.com/zhaoquan/freely/issues/IL1WI3
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:24:33Z'
updated_at: '2026-12-11T17:06:44Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T16:40:00Z'
closeout_note: 'dropped: 核心 AF_UNIX 是 raw-20261201T084708Z 的 known-and-deferred non_goal；init
  WARN 重复 raw-20261208T152209Z；契约/门禁缺口 owner 为 raw-20261210T082815Z (GH #5270)。三部分均有覆盖者，无独立
  I-* owner。证据见 brainstorms.md 与双平台 comment。'
severity: P0
---

# fix: AF_UNIX RPC 无 Windows 回退（raw-20261201T084708Z 明确延后的 non-goal）

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**核心部分 = known-and-deferred；init 报成功部分 = duplicate。** 初版当成新发现是错的。

- `docs/B1-docs/raw-20261201T084708Z/issue.md:61`（GH #4798 / Gitee IKZEEH）已逐字记录同一失败：「`AttributeError: module 'socket' has no attribute 'AF_UNIX'` —— 原生 Windows CPython 不提供 socket.AF_UNIX」。其 `candidates.md:19-20` 把它显式列为 **non_goals**：「本轮不改 agent_working RPC 传输（AF_UNIX 需 daemon 端配套 TCP，独立 issue）」；`docs/B2-docs/runtime/sync-tooling-windows/raw-20261201T084708Z/code-reviews/implementation-decision-note.md:13` 的 `residual_risk` 写明「Windows AF_UNIX 仍不可用，需后续 TCP/named pipe 支持」。该轮只落地了 PROJECT_ROOT 那一半（`I-20261201T084708Z-A`）。
- 「init 把 A2A 启动失败只当 WARN 仍打印 init complete」= `docs/B1-docs/raw-20261208T152209Z/issue.md`（GH #5118）已提。

## 现状证据（HEAD 99444fe81，行号全部复核无误）

无任何 OS 分支或回退（对四个文件 grep `hasattr(socket|platform.system|sys.platform` 零命中）：

- `scripts/runtime/freely_db_manager.py:434,453,1899`
- `scripts/runtime/acp-bridge.py:829`
- `scripts/runtime/a2a_task.py:140,184,319`
- `scripts/runtime/agent_working.py:41,238`
- `freely_db_manager.py:87-88` `_socket_path` 返回 `f"/tmp/freely-db-{_short_hash(project)}.sock"`；全仓共 23 处硬编码 `/tmp/freely-*.sock`，分布在 10 个 runtime 脚本里。

## 初版的两处错误更正

1. **「A2A server 无法启动」不准确。** `scripts/runtime/a2a/a2a_server.py:384-394,830-855,898` **已经实现** `--listen-mode unix|tcp|both`（环境变量 `A2A_LISTEN_MODE`，默认 `unix`，`A2A_TCP_HOST=0.0.0.0`、`A2A_TCP_PORT=19100`）。真正 Unix-only 的是 `a2a_server.py:137-139` 的 `SQLiteTaskStore._db_rpc` —— 它无论 listen mode 是什么都走 AF_UNIX。**所以切 TCP listen mode 并不能解锁 Windows。**
2. 「init 仍 exit 0」属重复，见上。

## 仍然成立的新证据

- `docs/CROSS_PLATFORM_CONTRACT.md` 的 CP-001..CP-008 覆盖临时文件、PYTHONPATH、fcntl、MSYS pid、bash 解析、decode、UTF-8、长路径，**完全没有 socket / AF_UNIX 规则**。既然 raw-20261201T084708Z 已把它定为「独立 issue」，本 issue 就是那个 issue，需要同时补契约条目（建议 CP-009）与门禁检查。
- `README.md:117-123`「Windows 要求」只讲 Git Bash、`freely.cmd` shim、开发者模式符号链接，**从未说明 runtime 需要 POSIX socket**；`README.md:111` 还写依赖是「macOS / Linux」，与 Windows 章节自相矛盾。`AGENTS.md` / `CONSTITUTION.md` / `LAWS.md` / `PROJECT_INTENT.md` 全文 grep `windows|posix|跨平台` **零命中** —— Windows 支持范围从未被治理文档定义过。

## 修复方向

新增一个 daemon 端与全部客户端共用的传输开关（TCP loopback 或 named pipe），覆盖 `freely_db_manager.py`、`freely-db-cli`、`a2a_task.py`、`agent_working.py`、`acp-bridge.py` 以及 `a2a_server.py` 的 `SQLiteTaskStore._db_rpc`；同时补 CP-009 契约条目与 `cross-platform-gate.py` 检查项。socket 路径改用 `tempfile.gettempdir()` 而非字面 `/tmp`。

## 建议 severity

P0 成立（Windows 上 runtime 整体不可用），但应标注「已知延后项，本 issue 为其 follow-up」。

> **Freely 治理**：这是 raw issue `raw-20261210T082432Z`。实现前请用 `wt-create --raw-key 20261210T082432Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
