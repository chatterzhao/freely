---
schema_version: '1'
local_id: raw-20261207T070858Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T070858Z-A
platform_ids:
  github:
    issue_id: '4952'
    url: https://github.com/chatterzhao/freely/issues/4952
    synced_at: ''
  gitee:
    issue_id: IL10FT
    url: https://gitee.com/zhaoquan/freely/issues/IL10FT
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261207T070858Z/issues/I-20261207T070858Z-A.md
last_synced_comment_at:
  github: '2026-12-07T11:48:46Z'
  gitee: '2026-12-07T11:37:33Z'
hash: ''
created_at: '2026-12-07T07:08:58Z'
updated_at: '2026-12-07T11:48:46Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T070858Z-A
source_candidate: docs/B1-docs/raw-20261207T070858Z/candidates.md#C-20261207T070858Z-A
completed_at: '2026-12-07T11:45:00Z'
closeout_note: ''
severity: P2
---

# fix: doing 标签未在平台关闭时统一释放

## 现象
自举中两次被 raw replica 对账拦下（4794、4944），receipt 形如：
- github labels = [kind/raw, severity/p1]
- gitee  labels = [doing, kind/raw, severity/p1]
两平台 fingerprint 不一致 → content_diverged → pr-create / pr-merge 假拦截，只能人工改 Gitee 标签放行。

## 当前 doing 生命周期（代码位置）
1. 添加：docs/system/workspace/scripts/worktree/wt-create:428 调 platform-adapter.py claim-doing，给每个可读平台打 doing。
2. 释放：仅 docs/system/workspace/scripts/worktree/wt-close 的 _release_doing_readonly（:132，调用点 :1034 / :1110 / :1186），且都在「已确认平台已关闭」之后。
3. 真正关闭平台 issue 的位置：pr-merge-guarded 的 _sync_issues_changed_in_merge → bin/issue-sync batch（pr-merge-guarded:619-621），即 wt-close 之前。

## 根因（两层）
### 根因 1：doing 不在投影标签集内，任何 label 重写都会单平台静默摘除
issue_create_contract.labels_for() 只产出 kind/*,phase/*,severity/*，不含 doing。
lib-platform.sh 的 _gitee_update() 只写 title/body，不写 labels；cmd-update.sh 的 GitHub 路径却传 labels（_gh_update ... "$labels"）。
于是任何 issue-sync update：
- GitHub label 被整体重写 → doing 消失
- Gitee 不写 label → doing 残留
→ 平台间 label 结构性分叉，与 doing 释放时机无关也会发生。

### 根因 2：doing 释放时机晚于关闭点，且不与关闭原子绑定
平台关闭发生在 pr-merge-guarded 的 issue-sync batch；doing 释放发生在 wt-close。
即从 pr-merge 到 wt-close 之间，副本已 closed 但 still labeled doing；若这段窗口内任何 issue-sync update 把 GitHub 标签重写，就固定成上面的分叉。
（注：当前顺序是「先关闭、后释放」，不会造成他人抢单；问题是不一致与不原子，不是提前释放。）

## 影响
- 平台间 label 分叉 → raw 对账 content_diverged 永久假拦截，阻塞 pr-create / pr-merge / wt-close。
- doing 语义失真：已关闭的 issue 仍显示「有人在做」，或已认领的 issue 在部分平台看起来无人认领（可被他人抢）。
- 手工修标签成为常规操作，违反 fail-closed 与可重复性。

## 建议（需评审后实施）
1. 把 doing 释放绑定到「平台关闭」这一步：pr-merge-guarded 的 issue-sync batch 关闭路径、以及 wt-close 的 close-multi / close-dropped 路径，关闭成功后立即 release-doing（同一事务内、失败记 debt）。不要提前到 pr-create/pr-review。
2. 统一 label 写路径：Gitee update 也写 labels（_gitee_update 增加 --labels），使 kind/phase/severity 投影在两端一致。
3. 或在 canonical_projection 中把认领类标签（doing）与 phase/* 一样排除出比较，同时保留显式 doing 生命周期（与 1 配套，避免用「不比较」掩盖真分叉）。
4. 补回归：构造「GitHub 无 doing / Gitee 有 doing」的副本对，断言 reconcile 不因此分叉；并断言关闭后两平台 done。

## 复现
任取一个 raw，wt-create 认领（两平台打 doing）→ 执行一次 freely issue-sync update → GitHub doing 消失、Gitee 保留 → pr-create 对账即报 content_diverged。

> **Freely 治理**：这是 raw issue `raw-20261207T070858Z`。实现前请用 `wt-create --raw-key 20261207T070858Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-platform-1
- source: platform
- event: mirrored

## 补充分析：认领语义与「部分认领」缺口（2026-12-07）

### 1. 现状：已经是「任一可读平台有 doing 就拒绝」
`platform-adapter.py:claim_doing()`（:1100）遍历 configured_platforms，逐个 fetch labels：
- `holders = [p for p,labels in labels_by_platform.items() if "doing" in labels]`
- holders 非空 → `{"claimed": True, "acquired": False}` → CLI 退出码 3 → wt-create 拒绝建工位（wt-create:428-448）

所以「任一端有 doing 就不能认领」这条原则，**在两端都可读时已经成立**，与建议一致。

### 2. 真正缺口：平台不可读时会产生「部分认领」
`claim_doing` 对不可读平台只记 `degraded`，然后跳过：
- 若 GitHub 不可读、Gitee 可读 → 只在 Gitee 打 doing → `acquired=True`（failures 为空）
- 结果：GitHub 端从未有 doing。

后续任意一次 `issue-sync update`：
- GitHub：`_gh_update ... "$labels"` 用投影标签整体重写 → 无 doing（本来也没有）
- Gitee：`_gitee_update "$id" "$title" "$body"` 不写 labels → doing 残留

→ 两平台 labels 永久分叉 → `raw_reconciliation.canonical_projection` 比较 labels 时 `content_diverged` → pr-create/pr-merge 假拦截。这正是 4794、4944 的实际成因（不是「释放太早」，而是「从未在两端一致地打上」+「标签写路径不对称」）。

### 3. 建议（与一主多从设计联动(gitee:https://gitee.com/zhaoquan/freely/issues/IL10QM,)）
1. **认领读语义收紧**：任一配置平台不可读时，不得当作「未认领」。至少应把该平台标为 `unverified` 并：
   - 或阻塞认领（保守，但会重新引入网络阻塞）；
   - 或允许认领（记 sync-debt），但在后续平台恢复时**补打 doing**，保证两端一致。
   建议后者，并配合下面的 primary 模型：primary 必须可读（fail-closed），mirror 不可读记 debt 并补标。
2. **标签写路径统一**：`issue-sync update` 的 Gitee 分支应同样写 labels（`_gitee_update` 增加 `--labels`），否则任何标签状态都会在两端不对称。
3. **doing 释放绑定关闭点**：在 `issue-sync batch` 关闭路径与 `wt-close` 的 `close-multi`/`close-dropped` 成功后立即 `release-doing`（同一事务，失败记 debt）。不要提前到 pr-create/pr-review。
4. **对账容忍认领标签噪声**：在 1-3 完成前，可在 `canonical_projection` 中把认领类标签（doing）与 `phase/*` 一样排除比较；但这是缓解，不能替代 1-3，否则会掩盖真分叉。

### 4. 与「一主多从」的关系
认领状态属于「任务归属真相」，应该由 primary 平台承担权威读；mirror 仅作为交叉校验与尽力同步。详见新登记的「一主多从多平台」raw issue。


### comment-20261207T113733Z
- source: system
- event: promote_finalized
- children: ["I-20261207T070858Z-A"]

拆解为以下任务:
1. [I-20261207T070858Z-A](will-be-updated)

#### resolution-20261207T114900Z
- status: adopted
- reason: 补充分析中的标签写路径统一、关闭即释放 doing、投影排除认领噪声三条建议已在本 lane 实现；一主多从由 IL10QM 独立承接。
- resolved_by: codebuddy
