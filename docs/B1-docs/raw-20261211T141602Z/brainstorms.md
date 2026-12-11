---
b1_id: B1-20261211T141602Z
phase_state: completed
source_raw: raw-20261211T141602Z
source_url: https://github.com/chatterzhao/freely/issues/5467
produced_candidate: C-20261211T141602Z-A
created_at: 2026-12-11
---

# B1_IBM: gitee /search/issues 403 makes every wt-create fail-closed

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 端点: `/search/issues` → `docs/system/workspace/scripts/runtime/gitee-issue.py:305` `api_request(method="GET", path="/search/issues")`
  - 调用链: `search_raw_issue` → `docs/system/workspace/scripts/sync/platform-adapter.py:1289`（现 :1340+）；`_discover_one` → `:2424`；`discover_raw_replicas` → `:2485`
  - 门禁: `primary_unreadable` → `lifecycle/raw_reconciliation.py:283`
  - 既有同类: `raw-20261208T060346Z`（server-side search 替代全枚举，性能）、`raw-20261208T105122Z`（state=all 400）、`raw-20261207T055200Z`（transport failure != absence）、`raw-20261125T071429Z`（list 分页覆盖）
- 怀疑多份文档: 是——性能契约（用 search 不用 list）、fail-closed 语义（unknown != absence）、list 分页能力三者需交叉。
- 三类分层表:
  - 当前生效实现: `GiteeHandler.search_issues`（server-side search，单次读）—— 性能权威，健康 token 必走此路
  - 可用能力: `GiteeHandler.list_open_issue_records`（分页 list，caller 已用，能拿到全部 issue）
  - 历史约束: `raw-20261208T060346Z` 禁止全枚举（多分钟门禁停顿）；`raw-20261207T055200Z` 禁止把 transport 失败当 no-hit
- 矛盾清单: 性能契约要求"server-side search、不做全枚举"；但仓库级 token 无权 search（403）时该路径完全失效，导致所有 wt-create fail-closed。二者需兼容：健康 token 保持 search（性能），仅 403 时回退到 list（可用性），且回退不能静默、不能放宽 fail-closed。

### 外部锚点（引用原文，至少两类）

- 门禁源码真理: `lifecycle/raw_reconciliation.py:283`「primary_unreadable -> decision=block」—— fail-closed 语义不可放宽。
- 既有验收测试: `tests/test-platform-adapter-gitee-search.py::test_no_full_enumeration_under_any_result_size`「`list` full enumeration must be gone from search_raw_issue」—— 健康路径不得回退。
- 既有验收测试: `tests/test-gitee-search-known-id.py`「reconcile uses known platform_ids instead of full enumeration」—— 已知 id 路径保持。
- 历史 raw: `raw-20261207T055200Z`「A transport failure is NOT an observation of absence」—— 仅 403 回退，普通 transport 失败仍返回 None。
- 实测证据: `gitee-issue.py search --q raw-20261211T141602Z` → `GET /search/issues failed: HTTP 403: {"message":"仓库级私人令牌无权执行此操作"}`（stdout，rc=1）；同 token `gitee-issue.py list --state open` 正常返回全量 issue。

- 判定（五选一，必须给证据）: **实现缺口**——search 能力缺失（403）被误判为"无法确认事实"，触发全仓 fail-closed；存在等效可读路径（list）但未接入。
- 影响面: `GiteeHandler.search_issues`（加 403 检测 + list 回退）；不改 fail-closed 语义、不改 GitHub 侧、不读取令牌内容。

### 0.1 全局适配反思（四问）

- Q1 类别: 平台读取能力降级 + 可用性回退。
- Q2 职责边界: `search_issues` 拥有"选 read source"的职责；回退仍在该 handler 内，不新增第二套发现逻辑；`discover_raw_replicas` / 门禁语义不变。
- Q3 结构性冲突: 无。回退是同一 handler 内的能力补齐，不要求新工位或新流程。
- Q4 门禁失配: 无。只补"有等效可读路径"的回退；真正不可读（list 也失败）仍返回 None → unknown → fail-closed。

### 二元决策
**二元决策：继续**（单一 candidate C-20261211T141602Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL28KK 原文「仓库级私人令牌无权执行此操作」；证伪断言「仓库级 token 无 search 权限但 list 可用」经实测 `gitee-issue.py search` HTTP 403 / `list` 正常返回验证成立（证伪结论：断言为真）。

### 治理动作

- **继续**：单一 candidate `C-20261211T141602Z-A` → B2 物化 I-* → RED（403 回退测试）→ GREEN → pr-create。

## Input

- raw-20261211T141602Z（P0）：仓库级 Gitee token 无 search 权限，本机任何 raw 的 wt-create 全部 fail-closed，dogfood 循环完全停滞。
- 活体复现：本会话中 `wt-create 20261211T141947Z` / `20261211T101019Z` 均因 `gitee search_unreadable` + `github missing` 而 `raw-issue-pull failed`，工位创建被拒。

## Problem

见现象与根因。核心：search 403 被当作 primary_unreadable，但 list 可用。

## 方案评估

- 方案 A（选定）: `search_issues` 在显式 403 时回退到分页 `list` 本地过滤，保留健康 token 的 server-side search、保留失败读 fail-closed。
- 方案 B: 全面退回全枚举。否决——违反 raw-20261208T060346Z 性能契约。
- 方案 C: 放行 primary_unreadable。否决——放宽 fail-closed 语义，危险。

## 结论

继续，单一 candidate。验收：403 回退测试 RED→GREEN；健康 search 回归不破；真实 token 下 raw-issue-pull 可物化。
