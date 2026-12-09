---
schema_version: '1'
local_id: raw-20261208T073734Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T073734Z-A
platform_ids:
  gitee:
    issue_id: IL1BJS
    url: https://gitee.com/zhaoquan/freely/issues/IL1BJS
    synced_at: ''
  github:
    issue_id: '5013'
    url: https://github.com/chatterzhao/freely/issues/5013
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/pr-claim-doing/raw-20261208T073734Z/issues/I-20261208T073734Z-A.md
last_synced_comment_at:
  github: '2026-12-08T07:58:35Z'
  gitee: '2026-12-08T07:58:35Z'
hash: ''
created_at: '2026-12-08T07:37:35Z'
updated_at: '2026-12-08T08:37:40Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T073734Z-A
source_candidate: ''
completed_at: '2026-12-08T07:58:00Z'
closeout_note: ''
severity: P2
---

# feat: PR 认领(doing)协调：原子打标+二次确认+适配层参数

## 现象
多设备 / 多 agent harness 并发时，PR 生命周期缺少认领协调：
- issue 有 doing 租约（raw-20261204T134806Z / #4835），但 PR 没有对应认领；同一 raw-key 可能被多个 agent/设备各自建 PR、抢合并。
- 适配层 create_pr 未利用平台能力：Gitee v5 支持创建时 `labels`（原子打标），GitHub REST create-pull 无 labels 参数需事后 add；本地 platform-adapter 的 Gitee `create_pr` 只传 head/base/title/body，labels 未接。
- 认领缺二次确认（TOCTOU）：现有 claim_doing 打完 label 不再读回确认唯一持有。

## 根因
1. PR 认领无协调机制（issue 有，PR 无）。
2. 适配层能力建模滞后于平台（Gitee labels 未接；GitHub 两步路径未封装）。
3. 认领缺「创建→打标→二次确认唯一持有」闭环。

## 期望
1. 新增 `pr_create_with_claim(raw_key, ...)` 统一封装：
   - Gitee：`create_pr(labels="doing")` 原子打标，创建即持有。
   - GitHub：`create_pr()` → `add_label("doing")` → 二次查询。
   - 兜底：二次查询该 raw-key 下持有 doing 的 PR 是否 == 本次创建 PR，返回三态：acquired(唯一持有) / claimed(他人持有，让位) / degraded(降级记债)。
2. 适配层 `create_pr` 暴露并接入平台生命周期参数：
   - Gitee：`labels`(原子认领)、`ref_pull_request_numbers`(依赖 PR)、`prune_source_branch`(合并后删源分支)、`close_related_issue`(合并后关关联 issue)。
   - GitHub：对应可用的等价能力（label 走 issues/{number}/labels 两步等）。
3. 跨平台统一语义，二次确认是兜底，不因 Gitee 原子而省略。

## 边界（显式不重叠）
- 不涉及 Gitee v5 API 通道/issue 标签重构 —— 已有 raw-20261208T061941Z (#5007) 覆盖。
- 不重做 issue doing 租约 —— 已有 raw-20261204T134806Z (#4835) 覆盖，本 raw 是其 PR 延伸。
- 不改合并串行语义（merge-lock 已合入 raw-20261207T095916Z）。
- 不引入 auto_stop_at（环终点配置，另维度，单独评估）。

## 验收标准
1. Gitee create_pr 带 labels 原子打标，创建即持有 doing。
2. GitHub create→add_label 两步可走通，二次查询确认持有。
3. 二次确认三态正确：唯一持有→继续；他人持有→让位；平台不可读→记 sync-debt 降级。
4. 既有 pr-create-guarded / 平台 PR 流程回归不破。

## 证据
- platform-adapter.py Gitee `create_pr` 未传 labels（现状）；create_pull 连接器 schema 亦未暴露 labels（能力滞后两层）。
- Gitee v5 API `POST /pulls` 支持 `labels`/`ref_pull_request_numbers`/`prune_source_branch`/`close_related_issue`。
- GitHub REST `POST /repos/{owner}/{repo}/pulls` 无 labels 参数。

> **Freely 治理**：这是 raw issue `raw-20261208T073734Z`。实现前请用 `wt-create --raw-key 20261208T073734Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T075835Z
- source: system
- event: promote_finalized
- children: ["I-20261208T073734Z-A"]

拆解为以下任务:
1. [I-20261208T073734Z-A](will-be-updated)
