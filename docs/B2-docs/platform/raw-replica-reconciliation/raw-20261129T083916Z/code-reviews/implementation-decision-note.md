---
issue_id: I-20261129T083916Z-A
issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/issues/I-20261129T083916Z-A.md
phase_state: done_b2_ibm
---

## Implementation Decision Note

- issue_id: I-20261129T083916Z-A
- issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/issues/I-20261129T083916Z-A.md

- decision: 在 effect 层按本地 `phase_state` 选平台关闭原因（`dropped→not planned`、`absorbed→completed`），在 adapter CLI 层新增 `reason` 位置参数并对取值做白名单校验后透传给 `close_local_id(close_reason=...) → handler.close_issue`；同时把 `close-local-id` / `close-local-ids` 的 argv 契约固定为「kind 在前、reason 在后」，纠正 `cmd-close.sh:157` 把 `"completed"` 传进 kind 位的既有漂移。执行原语（`_close_from_truth`、`_close_local_id_exit_code`）与认证口径零改动。

- why_this: 缺口是「谁选原因」与「CLI 是否透传」，而不是「怎么关」。`close_local_id` 与 `_close_from_truth` 已经支持 `close_reason`（`platform-adapter.py:1325-1326`、`:1376`），因此补两端即可让相位语义到达平台，改动面小且不触碰 0/3/1 分类逻辑。把原因选择放在 effect 而不是 adapter，是因为只有 effect 拿得到严格校验过的 canonical metadata（`contract_transition(..., "platform_closed")` 的产物），adapter 只应执行。原因用白名单前置校验，是因为非法 `--reason` 一旦交给远端 `gh`，失败点会跑到平台侧且难以区分「命令拼错」与「平台拒绝」。argv 只追加不改义，使老调用方（不传 reason）行为不变。

- alternatives_considered: 直接让 strict close 走 `close_dropped`（复用现成 `not planned`，但引入「先评论再关闭」阶段与 `_dropped`/退出码 1 语义，形成第二套关闭语义，否决）；在 adapter 内部按标题或本地库猜相位（把生命周期判断下沉到平台适配层，职责倒置，否决）；让 `close-orphans` 承担 dropped 修补（它固定 `completed`，且批量路径语义不同，本 lane 不扩大 scope，否决）；把三条 raw 直接改成 absorbed 以复用 `completed`（伪造生命周期，违反 `docs/LAWS.md` §2C，否决）。

- boundary_non_goals: 不改 `raw_metadata_contract` 的终态字段要求；不改 `_close_from_truth` / `_close_local_id_exit_code` 的健康判定（partial 仍 rc 3 + 本地不认证 + 可重试）；不合并 `close_dropped` 与 strict close；不让 `close-orphans` 传 dropped 原因；不新增平台写通道（不直调平台 API / `gh` / `gitee-issue.py`）；不修改 Gitee 关闭文案语义；不处理三条 raw 之外的 dropped 副本。

- residual_risk: ① `close-orphans` 仍固定 `completed`，若被用来修 dropped 副本仍会丢原因（缓解：pre-tests 声明为非目标，dropped 只走 strict close）；② GitHub 之外的平台无 `not planned` 概念，Gitee 侧只保证「关闭」不保证原因语义（缓解：本 lane 只对 GitHub 原因断言）；③ 若关闭瞬间有人 reopen，`all_closed` 会得 rc 3 而非假成功，需重试（这是期望行为，已写进 AT-004 的执行说明）；④ 三条 raw 的 `closeout_note` 为统一占位文案，收口复核时以真实平台状态为准而非缓存；⑤ **RED 阶段发现的新事实**：六份副本早在 2026-11-26 已 CLOSED，本地 `platform_state: open` 是未认证缓存——历史已关闭副本的 GitHub `state_reason` 无法通过 `close` 回改（实测 #4075 仍为 `COMPLETED`），因此本 lane 的原因修复只对「未来关闭 open 副本」生效，历史原因作为既成事实记录，不承诺回改。
