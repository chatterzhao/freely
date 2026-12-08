---
b1_id: B1-20261208T080623Z
phase_state: completed
source_raw: raw-20261208T080623Z
source_url: https://github.com/chatterzhao/freely/issues/5018
produced_candidate: C-20261208T080623Z-A
created_at: 2026-12-08
---

# B1_IBM: doing 认领标签 Gitee 被整组替换静默丢失

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）：
  - 标签写路径 `labels_for` / `_gitee_update` / `--labels` → 命中 `docs/system/workspace/scripts/sync/issue_create_contract.py:84`、`bin/issue-sync.d/lib-platform.sh:103`、`docs/system/workspace/scripts/runtime/gitee-issue.py:248-262`。
  - 认领标签 `DOING_LABEL` / `claim_doing` / `add_label` / `doing` → 命中 `platform-adapter.py:1137/789-960`（GiteeHandler._current_labels/add_label/remove_label 已 preserve）、`doing_status`。
  - 对账 `canonical_projection` / `raw_reconciliation` → 命中 `docs/system/workspace/scripts/lifecycle/raw_reconciliation.py:136-149`。
- 怀疑多份文档：是——「issue-sync 写路径（全量替换，丢 doing）」「platform-adapter 的 add_label/remove_label（读-改-写 preserve 已有标签）」「raw_reconciliation（显式排除 doing）」三条路径对 doing 的处理不一致。
- 三类分层表：
  - 当前生效实现（危险路径）：`bin/issue-sync.d/lib-platform.sh:_gitee_update` → `gitee-issue.py update --labels <文档派生>` → PATCH 整组替换。
  - 当前生效实现（正确路径）：`platform-adapter.py:GiteeHandler.add_label/remove_label` 先 `_current_labels` 读再并/差写。
  - 当前权威恢复点：`issue_create_contract.py:labels_for` 只产出 kind/phase/severity，`DOING_LABEL = "doing"`。
- 矛盾清单：issue-sync 的 `update`/`batch` 走 `_gitee_update` 整组替换，`labels_for` 不含 doing → 任何 update/batch 抹掉 doing；而 `add_label` 却会 preserve——同一 `doing` 标签两条写路径行为矛盾。
- 二元决策：**继续**。方向：item #1（标签写 preserve doing）作为本轮交付；item #2（CAS/fencing）、#3（对账自愈）、#4（租约 TTL）拆为后续 candidate/raw。

### 外部锚点（引用原文，至少两类）

- 根因代码：`issue_create_contract.py:84-90`「def labels_for(kind, phase, severity)... labels = f"kind/..."」——文档派生 labels 从不含 doing。
- 写路径证据：`lib-platform.sh:103-108`「_gitee_update ... args=(update "$num" --title --body); ... --labels "$labels"」；`gitee-issue.py:248-262`「PATCH ... "labels": args.labels」——整组替换。
- 正确范式：`platform-adapter.py:933-941`「_current_labels ... return [l.get("name")...]」+「add_label 读当前 labels 再写并集」。
- 对账事实：`raw_reconciliation.py:143-146`「`doing` is a cross-device claim label ... Platforms may drop it independently on label rewrites」。
- 实测：本会话 wt-create 认领后，本轮 `wt-create` 输出「已认领（doing 标签 + 本地归属已写）✓」（#4999 退出码修复已生效，无 ValueError）。

- 判定（五选一）：**bug**——同一 `doing` 标签的写语义不一致：issue-sync 更新路径全量替换静默丢 doing，属真实数据丢失。
- 与既有断言的冲突：无——修复使 issue-sync 写路径向 add_label 的 preserve 语义收敛。
- 影响面：`gitee-issue.py`（新增 `--preserve-doing` 与纯函数）、`lib-platform.sh:_gitee_update`（传 flag）、新增回归测试；不改 add_label/remove_label 语义。

## 0.1 全局适配反思（四问）

- Q1 类别：治理元数据修复（跨平台认领标签写保真）。
- Q2 职责边界：`doing` 标签唯一真源为 `platform-adapter.DOING_LABEL` 与 claim 生命周期；issue-sync 是写镜像，必须 preserve 而非决定 doing。
- Q3 结构性冲突：无——加 flag 不改 label 真源，不要求额外工位/流程。
- Q4 门禁失配：无——不动门禁判据，只修写路径。

## Input

- raw-20261208T080623Z（GitHub #5018 / Gitee IL），P1，kind=fix。

## Problem

- issue-sync 的 `update`/`batch` 走 `_gitee_update` 用 `labels_for()`（kind/phase/severity）整组替换 Gitee 标签；`doing` 不在其中，导致任何 update/batch 静默抹掉活跃认领标签，引发「两人同时做同一 issue」。

## Brainstorm

### Option A: 写路径 preserve doing（推荐，本轮交付）
- `gitee-issue.py` 加 `--preserve-doing`：update 且带 labels 时读当前 labels，若含 `doing` 则并入待写 labels；`_gitee_update` 传该 flag。add_label/remove_label 不传（它们已有明确的并/差语义，remove 必须能摘 doing）。
- 好处：精准修复主因，与 add_label 语义一致；完整保留 remove_label 能力。
- 代价：需一次额外 GET 读当前 labels。

### Option B: 直接复用 `GiteeHandler.add_label` 思路在 shell 里读-改-写（否决）
- 在 bash 里 get+merge，逻辑分散、易错，且与 Python 端 `_current_labels` 重复造轮子。

### Option C: 全量原子租约/CAS（#2/#4，后续）
- 引入集中租约 + TTL 续期 + fencing。收益高但规模大，属长期演进，不在本轮。

## Decision: Option A + 拆分后续

- 理由：本轮交付 item #1（preserve doing，主因），测试钉住；item #2（并发 CAS/fencing）、#3（对账自愈）、#4（租约 TTL）作为后续 candidate/raw 显式记录，不静默丢弃。
- 保底：add_label/remove_label 语义不变；`--preserve-doing` 只增加、不删除。

## Candidate

- candidate_id: C-20261208T080623Z-A
- status: promoted
- milestone: M-20261208T080623Z-A
- promoted_issue_id: I-20261208T080623Z-A
- follow_up_candidates: C-20261208T080623Z-B（对账自愈 doing 丢失）、C-20261208T080623Z-C（并发认领 fencing / 软信号租约演进，needs_research）