---
b1_id: B1-20261209T083444Z
phase_state: completed
source_raw: raw-20261209T083444Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1NKW
produced_candidate: C-20261209T083444Z-A
created_at: 2026-12-09
---

# B1_IBM: replica 门禁 labels 真源不一致 / 未登记副本导致永久 content_diverged

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- **关键词族表（搜 `docs/`、`bin/`、`docs/system/workspace/scripts/`）**
  - 门禁名 `raw-reconciliation-gate` / `content_diverged` / `reconcile` → `docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py`、`lifecycle/raw_reconciliation.py`
  - 标签名 `labels_for` / `_labels` / `labels` → `docs/system/workspace/scripts/sync/issue_create_contract.py`、`bin/issue-sync.d/lib-content.sh`
  - 副本发现 `_gitee_find_by_local_id` / `_gitee_resolve_issue_number` / `discover_raw_replicas` / `platform_ids` → `bin/issue-sync.d/lib-platform.sh`、`sync/platform-adapter.py`
- **怀疑多份文档**：labels 至少三处表述——① 门禁读侧 `_local_record`（只读显式 `labels:` 字段，缺省 `[]`）；② 写侧 `_labels→labels_for`（始终推导 kind/phase/severity）；③ `canonical_projection`（比较时剔除 `phase/*`、小写化，并提供 `fingerprint_no_labels` 跳过 labels）。三者需交叉。
- **三类分层表**

| 层次 | 路径 | 权重 |
|---|---|---|
| 当前生效实现 | `_local_record`（gate）、`_labels`（写侧）、`canonical_projection`（比较） | 现状，需交叉验算 |
| 历史局部文档 | raw-20261208T110554Z / raw-20261208T112238Z 引入的 `fingerprint_no_labels`、absorbed-pending-close 注释 | 仅背景：说明 labels/phase 比较已被弱化 |
| 当前权威恢复点 | `raw_reconciliation.reconcile` 的比较分支 + `discover_raw_replicas` | 当前真相 |

- **矛盾清单**
  - 门禁读侧显式 `labels:` 缺省 `[]`；写侧 `labels_for` 始终推导 → 两套真源。但 `canonical_projection` 的 `fingerprint_no_labels` 已在「local 无 labels」时跳过 labels 比较 → **labels 双源对 local-vs-platform 不再致命**，仅 platform-vs-platform 用全指纹时才有影响。
  - 实测 `raw-20261209T023737Z`：gitee 副本 `IL1I5N` **已 closed 且标题/正文陈旧**（旧标题），github 为最新 → 真正 divergence 是 **gitee 未刷新**。而 `issue-sync update` 对该 raw 报 gitee=skipped：根因是 `_gitee_find_by_local_id` 只在 `--state open` 中按 `[RAW-key]` 搜标题，已关闭的 gitee 副本搜不到 → 永不更新 → 死锁。
  - `content_diverged` 的 `suggested_command` 指向 `issue-sync update`，但对已关闭副本结构性无效（因为 update 找不到它）→ 建议不诚实（期望#5）。
- **二元决策**：**继续**。方向：①`_gitee_find_by_local_id` 改为跨状态（open+closed，分页）查找副本，使 update 能刷新陈旧/已关闭副本（打破死锁，令 suggested_command 诚实）；②门禁新增独立 `unregistered_replica` 诊断：某配置平台在平台上存在副本但本地 `platform_ids` 未登记时明确报出（期望#6）。labels 双源当前已被 `fingerprint_no_labels` 缓解，作为已知设计债记录，不在本轮改动比较语义（避免回归）。

### 外部锚点（引用原文）

- **既有验收测试**：`docs/system/workspace/scripts/tests/test-issue-sync-modules.py:119`「issue_create_contract.py owns strip_frontmatter/platform_body/labels_for」。
- **门禁源码注释/理由**：`raw_reconciliation.py:163`「A raw document without an explicit `labels` field cannot assert platform labels ... Keep a second fingerprint so the local-vs-platform comparison can skip it」——证明 labels 比较已被有意弱化。
- **既有同类实现**：`bin/issue-sync.d/cmd-close.sh:84`「close fallback: found GitHub #$gh_id by raw-key search」——已有「按 raw key 搜索发现副本」的先例，本轮把同一模式补到 update 的 gitee 侧 + 跨状态。
- **既有实现**：`_gitee_resolve_issue_number` 已有 `_gitee_find_by_local_id` 回退并 `_update_platform_ids` 登记——证明「搜索发现→登记」是既有设计，只是搜索范围过窄。

- **判定**：**实现偏差**。副本发现逻辑只在 open 状态搜索，导致已关闭副本不可更新；门禁缺少未登记副本的独立诊断。
- **与既有断言的冲突**：无。不放松门禁强度，只修正发现范围与诊断。
- **影响面**：`bin/issue-sync.d/lib-platform.sh`、`lifecycle/raw-reconciliation-gate.py`、对应测试。

## 0.1 全局适配反思（四问）

- **Q1 类别**：副本传播 / 治理元数据修复。
- **Q2 职责边界**：副本发现归 `issue-sync` 写侧；诊断归 `raw-reconciliation-gate` 读侧；两者共享 `platform_ids` 真源。
- **Q3 结构性冲突**：无。跨状态搜索只扩大发现范围，不会要求反设计。
- **Q4 门禁失配**：门禁测「副本内容一致」，缺陷在于「无法通过 update 修复」；本轮让 update 可修复，并补诊断，不放宽判据。

## Input

- raw：`raw-20261209T083444Z`（Gitee IL1NKW / GitHub #5196），P1。
- 现象：`wt-close` 在 replica reconciliation 上永久 `content_diverged`；`issue-sync update` 报 success 但 labels/内容未变；gitee 副本未登记且陈旧。

## Problem

1. `_gitee_find_by_local_id` 仅搜 `--state open`，已关闭/陈旧副本搜不到 → `issue-sync update` 对 gitee `skipped` → 副本永不刷新 → 永久 `content_diverged`。
2. 门禁缺 `unregistered_replica` 诊断，未登记副本只表现为 skipped。
3. labels 读/写真源不一致（当前由 `fingerprint_no_labels` 缓解，记为设计债）。

## Brainstorm

- **Option A**：让 `issue-sync update` 直接读平台 API 按 raw key 搜全状态并刷新 + 登记。→ 打破死锁。
- **Option B**：只在门禁侧改，放宽 labels 比较。→ 掩盖真实陈旧，不修根因。
- **Option C**：新增独立 `issue-sync register-replica` 命令人工登记。→ 需人工，不自动。

## Decision: Option A（跨状态自动发现+刷新）+ 门禁补 `unregistered_replica` 诊断

- `_gitee_find_by_local_id` 改为分页遍历 `--state all`，命中 `[RAW-<key>]` 即登记并刷新。
- 门禁：对每个配置平台，若 `discover_raw_replicas` 返回 ok 副本但本地 `platform_ids` 无该平台 → `unregistered_replica`（fail-closed，suggested_command 指向 `issue-sync update`）。
- labels 双源作为已知设计债记录，不在本轮改比较语义（避免回归）。

## Candidate

- candidate_id: C-20261209T083444Z-A
- status: promoted
- milestone: M-20261209T083444Z-A
- promoted_issue_id: I-20261209T083444Z-A
