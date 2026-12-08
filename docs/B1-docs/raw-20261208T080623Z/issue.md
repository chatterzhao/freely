---
schema_version: '1'
local_id: raw-20261208T080623Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T080623Z-A
platform_ids:
  gitee:
    issue_id: IL1C5J
    url: https://gitee.com/zhaoquan/freely/issues/IL1C5J
    synced_at: ''
  github:
    issue_id: '5018'
    url: https://github.com/chatterzhao/freely/issues/5018
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/issues/I-20261208T080623Z-A.md
last_synced_comment_at:
  github: '2026-12-08T08:49:20Z'
  gitee: '2026-12-08T08:49:20Z'
hash: ''
created_at: '2026-12-08T08:06:24Z'
updated_at: '2026-12-08T08:49:31Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T080623Z-A
source_candidate: ''
completed_at: '2026-12-08T08:49:19Z'
closeout_note: ''
severity: P1
---

# fix: doing 认领标签 Gitee 被整组替换静默丢失

## 现象

`doing` 认领标签在 Gitee 上不稳定，会被**静默抹掉**，导致"两人做同一 issue"的争抢。open 任务被并发重复认领的根本原因是标签写路径的全量替换 + 无 CAS + 对账自愈缺失。

## 根因（三段，均已查实）

### 1. Gitee 标签写是全量替换，会丢掉 `doing`
- `issue_create_contract.py:labels_for()`（`bin/issue-sync.d/_labels` 唯一真源）只返回 `kind/*, phase/*, severity/*`，**从不包含 `doing`**。
- `bin/issue-sync.d/lib-platform.sh:_gitee_update()` 用 `--labels "<文档派生 labels>"` 整组写。
- `gitee-issue.py:cmd_update()` 用 `PATCH {"labels": [...]}`——Gitee 语义是**整组替换**。
- 结论：任何一次 `issue-sync update`/`batch`（提 PR 对账修复、反馈编辑、merge 时 batch）打到 Gitee，都会把标签**整组替换成 kind/phase/severity**，正在持有的 `doing` 被抹掉。
- GitHub 侧较安全（`add_label` 走 `gh --add-label`，增删原子）；但跨平台认领取决于最弱一侧，Gitee 一侧即全局漏洞。

### 2. 认领本身是 check-then-act，无 CAS
- `claim_doing()`＝`doing_status()`（读）→ 无 holder → `add_label("doing")`（写）。
- 两个 session 同时读到"无人持有"→ 同时 `add_label`：GitHub `--add-label` 是 additive，**两边都成功、两边都 acquired**；Gitee 的 `add_label` 也是读-改-写。认领不是原子的。

### 3. 对账把 `doing` 完全排除，丢失无法自愈
- `raw_reconciliation.py:141-148` 显式 `doing` 不在 projection，注释明说"Platforms may drop it independently on label rewrites"。
- 后果：`doing` 被抹掉后，replica 对账**既检测不到、也不会补回、也不会告警**，静默消失。

## 期望（行业惯例：label ≠ lock，要么补原子性/租约，要么当软信号）

1. **标签写必须 preserve `doing`**：`_gitee_update`/`issue-sync update`/`batch` 写标签前先读当前平台 labels，写回 `文档派生 labels ∪ {doing(若已存在)}`，绝不全量替换丢 doing。
2. **认领加 fencing/条件写**：claim 时写 `claim_id`/owner 标识（本地记录已有），release 与任何会改写标签的操作前校验所有权，只有本人能摘、别人改写时不丢 doing。
3. **对账自愈而非无视**：`raw_reconciliation` 不把 `doing` 完全排除——本地 `doing-claims/<raw>.json` 仍 claim 但平台缺 doing 时，告警或补回；有 ownership 记录才谈得上"谁真的持有"。
4. 可选（长期）：把 `doing` 从"平台标签锁"演进为"本地/集中租约 + TTL 续期 + 平台标签软信号"，避免把锁语义寄托在非原子、可被整组替换的平台标签上。

## 验收标准

1. 构造复现：给某 raw 的 Gitee issue 打上 `doing` → 执行 `freely issue-sync update <raw>` → `doing` 仍在（不丢）。
2. 并发认领：两个进程同时 claim 同一 raw，只有一个 acquired（或 fencing 拦截），另一个得到明确 holding 提示。
3. 对账：本地 record 仍 claim 而平台丢 doing → 对账能识别并提示/补回。
4. `bin/test-all --ci` 回归绿，证据绑定 HEAD。

> **Freely 治理**：这是 raw issue `raw-20261208T080623Z`。实现前请用 `wt-create --raw-key 20261208T080623Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T084920Z
- source: system
- event: promote_finalized
- children: ["I-20261208T080623Z-A"]

拆解为以下任务:
1. [I-20261208T080623Z-A](will-be-updated)
