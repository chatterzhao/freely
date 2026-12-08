---
b1_id: B1-20261208T105122Z
phase_state: completed
source_raw: raw-20261208T105122Z
source_url: https://github.com/chatterzhao/freely/issues/5034
produced_candidate: C-20261208T105122Z-A
created_at: 2026-12-08
---

# B1_IBM: 平台副本探测误判为不可读，阻断 wt-create

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组，搜 `docs/`、`bin/`、`.freely/`）：

| 关键词族 | 关键词 | 主要命中 |
|---|---|---|
| 功能名/机制名 | `search_raw_issue`、`search_issues`、`discover_raw_replicas` | `docs/system/workspace/scripts/sync/platform-adapter.py:1002,1689,1851` |
| 字段名/参数 | `state=all`、`state="open"`、`GITEE_ACCESS_TOKEN` | `platform-adapter.py:1006`；`docs/system/workspace/scripts/runtime/gitee-issue.py:305`；`docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py:42` |
| 命令名/门禁名 | `wt-create`、`raw-reconciliation-gate`、`transport_unavailable`、`search_unreadable` | `docs/system/workspace/scripts/worktree/wt-create:391-400`；`docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:76`；`platform-adapter.py:1811,1830` |
| raw key | `raw-20261208T060346Z`、`raw-20261208T061941Z`、`raw-20261207T055200Z` | `gitee-issue.py:283-307`；`docs/milestones.md`；`platform-adapter.py:545-548` |
| 环境/输出 | `FORCE_COLOR`、`CLICOLOR_FORCE`、`gh issue list --json` | 本轮实测；`platform-adapter.py:531-556` |

- 怀疑多份文档：是。`platform-adapter.py` 既有「服务端搜索取代 20 页全枚举」的新契约，也有 `raw-issue-pull`、`wt-create` 中围绕旧枚举行为的兜底注释；只读其中一份会误判。
- 三类分层表：

| 分层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `docs/system/workspace/scripts/sync/platform-adapter.py:1002-1031`（Gitee search）、`:528-556`（GitHub search） | 现状 |
| 历史局部文档 | `docs/B2-docs/ibm/_legacy/raw-MIGRATED-raw-issue-pull*` | 仅背景，不能当现状 |
| 当前权威恢复点 | `docs/system/workspace/scripts/runtime/gitee-issue.py:283-307`（Gitee v5 契约）；`docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py`（行为钉子） | 当前真相 |

- 矛盾清单：`platform-adapter.py:1004-1006` 注释声称 `state=all` 保留历史副本覆盖，但 `gitee-issue.py:305` 把 `state` 作为独立查询参数直接透传 Gitee v5；实测 Gitee 对 `state=all` 返回 `HTTP 400 {"messages":["state does not have a valid value"]}`。既有测试 `test-platform-adapter-gitee-search.py:42` 的 fixture 使用 `state: open`，从未覆盖 `all`。GitHub handler 的 `state=all` 语义不能照搬。
- 二元决策：**继续**（修 adapter，方向为「按平台契约归一化 state + subprocess 机器可读输出」）。不 dropped：本问题是当前吃狗粮实测阻断，没有被任何其他 issue/实现覆盖。

### 外部锚点（引用原文，至少两类）

- 设计文档/实现契约：`docs/system/workspace/scripts/runtime/gitee-issue.py:286-290`「Gitee's search endpoint returns a BARE list ... `repo` and `state` are SEPARATE query params: putting `is:open` in `q` does not filter on Gitee, and `repo:` in `q` is wider than the dedicated `repo` param.」
- 既有验收测试：`docs/system/workspace/scripts/tests/test-platform-adapter-gitee-search.py:59-62`「`list` full enumeration must be gone from search_raw_issue」；同文件 `:42,44` fixture 查询 `{"state": "open"}`。
- 门禁源码注释：`docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py:76`「platform-to-platform fact stays fail-closed.」读取失败必须是 unknown/debt，不能伪造 absence。
- 既有同类实现：`docs/system/workspace/scripts/sync/platform-adapter.py:543-548`「A transport failure is NOT an observation of absence. Fall back to REST; only a confirmed REST result may be read as presence or absence.」
- 实测证据：Gitee `GET /v5/search/issues?state=all` → HTTP 400；`state=""` 返回 open+closed（验证 `IL1A4W` closed 与 `IL1AFO` open 同列表），`state=open`/`state=closed` 分别可用。gh 输出在 `FORCE_COLOR=1` 下为 `\x1b[1;37m[\x1b[m...`，`json.loads` 抛 `JSONDecodeError`。

- 判定（五选一，附证据）：**bug（实现偏差）**。实现把 GitHub 的 `state=all` 语义照搬到 Gitee，且把 CLI 颜色输出当合法 JSON；两处均使「读取失败」被降级为 unknown，违反 fail-closed 契约。
- 与既有断言的冲突：有。`test-platform-adapter-gitee-search.py` 钉住「一次服务端读」，而修复若用 open+closed 两次读会与该断言冲突；因此选择把 `all` 映射为空 `state` 的单次读方案。
- 影响面：`platform-adapter.py` 的 Gitee/GitHub 副本搜索路径、`wt-create` 前置校验、`raw-issue-pull` 物化、相关回归测试。

## 0.1 全局适配反思（四问）

- Q1 类别：副本传播 + 流程能力（平台探测失败使所有平台来源工位无法创建）。
- Q2 职责边界：`gitee-issue.py` 拥有 Gitee v5 HTTP 契约；`platform-adapter.py` 拥有跨平台归一化与 unknown 分层；`wt-create` 只消费门禁结论，不改判据。
- Q3 结构性冲突：若把「平台不可读」直接当「没有副本」，会产生「每个 issue 都要手工建工位」的反设计；必须保持 unknown=debt，不绕过门禁。
- Q4 门禁失配：现有测试只钉「一次读、无全枚举」，不钉 state 取值合法性；先补判据（断言 state 映射 + 合法 JSON 解析），再放行，不就地放宽 gate。

## Input

- raw issue：`docs/B1-docs/raw-20261208T105122Z/issue.md`，Gitee `IL1ECE`、GitHub `#5034`。
- 现场：吃狗粮创建 `raw-20261208T095516Z` 工位时，`wt-create` 报 `configured raw replicas are inconsistent or unavailable`；Gitee 探测 `search_unreadable: empty response`，GitHub 探测 `transport_unavailable`。

## Brainstorm

### Option A: Gitee `state=all` → 空 `state` 单次查询

Gitee v5 的空 `state` 同时返回 open 与 closed（实测）。在 `GiteeHandler.search_issues` 归一化 `all`→`""`，保持「一次服务端读」契约与历史副本覆盖。

### Option B: open + closed 两次查询并去重

确定覆盖两种状态，但破坏既有测试「one server-side read」断言，且翻倍网络读。

### Option C: 吞掉错误、把 400 当 no-hit

直接拒绝：把读取失败当 absence，违反 `raw-reconciliation-gate.py:76` 的 fail-closed 契约。

### Option D: GitHub CLI 输出剥离 ANSI / 禁用颜色

给 `gh` 子进程传 `NO_COLOR=1, CLICOLOR=0, CLICOLOR_FORCE=0, GH_FORCE_TTY=0`，使 `--json` 输出可直接解析；对解析异常保持 unknown，不静默吞成 None。

## Decision: Option A + D（同一 candidate，两个同根因改动）

- A 保留单次读与历史覆盖，且与既有测试断言一致。
- D 修复同一「平台探测误判不可读」链路的第二处根因；两处都是 subprocess/参数未归一化，拆两个工位的收益低于一起治理的成本。
- 不在本轮改 `wt-create` 门禁语义；unknown 仍记 sync-debt。

## Candidate

- candidate_id: C-20261208T105122Z-A
- status: promoted
- milestone: M-20261208T105122Z-A
- promoted_issue_id: I-20261208T105122Z-A
