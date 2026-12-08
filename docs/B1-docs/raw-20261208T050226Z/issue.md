---
schema_version: '1'
local_id: raw-20261208T050226Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T050226Z-A
platform_ids:
  gitee:
    issue_id: IL19AS
    url: https://gitee.com/zhaoquan/freely/issues/IL19AS
    synced_at: ''
  github:
    issue_id: '4993'
    url: https://github.com/chatterzhao/freely/issues/4993
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/develop-ff-before-merge/raw-20261208T050226Z/issues/I-20261208T050226Z-A.md
last_synced_comment_at:
  github: '2026-12-08T06:53:06Z'
  gitee: '2026-12-08T06:53:06Z'
hash: ''
created_at: '2026-12-08T05:02:26Z'
updated_at: '2026-12-08T06:54:58Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T050226Z-A
source_candidate: docs/B1-docs/raw-20261208T050226Z/candidates.md#C-20261208T050226Z-A
completed_at: '2026-12-08T06:45:00Z'
closeout_note: ''
severity: P2
---

# fix: merge 前未 ff 本地 develop → 并发时推送被拒/PR 误关

## 现象（2026-12-08 自举实测，raw-20261207T095916Z 收口时连续踩到）

在多会话/多克隆并发合并 develop 时，`pr-create-guarded` 与 `pr-merge-guarded` 用**本地过期的 `develop` ref** 做治理基线，且 `pr-merge-guarded` 不在合并前 fast-forward 本地 develop，导致三连故障：

1. **GATE 1 误判**：本地 `develop` 落后 `origin/develop` 6~9 个提交时，`pr-create-guarded` Step 2c 用 `governance-merge-gate --range develop..HEAD`，把**别的会话已合入 origin/develop 的 raw issue**（如 raw-20261207T125145Z、raw-20261104T080152Z 的 issue.md）当成"本 PR 混入的 foreign raw"，报 `GATE 1: timestamp mismatch`，本 PR 被误拦。
2. **推送被拒 + PR 提前关闭 + 合并悬空**：`pr-merge-guarded` 的 `do_initial_merge` 只 `git fetch origin develop`，**不 fast-forward 本地 develop** 就 merge source，得到基于过期 develop 的 merge commit；随后 `git push` 因 remote 又推进而 `non-fast-forward` 被拒。更糟的是脚本在**推送成功之前**就关闭了 PR（`merge committed. Closing PR #4990`），于是出现「PR 已 CLOSED、develop 未推送、本地悬空 merge commit」的破窗状态，只能人工 reset 恢复。
3. **裸命令 not found**：`pr-merge-guarded` 约 `:478` 直接调用 `freely develop-push ...`（裸 `freely`），在未把 `bin/` 加入 PATH 的直跑场景报 `freely: command not found`，掩盖真实错误。

## 根因

- 治理/合并基线绑定到**本地可变 develop ref**，而不是本次 fetch 到的最新 `origin/develop`（FETCH_HEAD）。
- `do_initial_merge` 缺少「拿到 merge lock 后先把本地 develop fast-forward 到 origin/develop」的前置步骤。
- PR 关闭动作排在 `develop push` 成功之前，缺少「push 成功才算 merge 完成」的顺序保证。
- 脚本内部调用其他 freely 命令用裸名而非 `$ROOT_DIR/bin/freely`。

## 期望

1. `pr-create-guarded` / `pr-merge-guarded` 在治理门禁与合并前，先把本地 `develop` fast-forward 到本次 fetch 的 `origin/develop`（在 merge lock 保护下），保证 `gate --range develop..HEAD` 只含本分支改动。
2. `pr-merge-guarded`：**只有 develop 成功推送到所有平台后**才关闭 PR；push 失败时保持 PR 打开并给出可操作恢复（integrate upstream → 重试），不得留下「PR 已关闭 + develop 未推送」状态。
3. 脚本内调用 freely 子命令使用 `$ROOT_DIR/bin/freely`（或 `./bin/freely`），不依赖 PATH。
4. 补契约测试：模拟「合并期间 origin/develop 又推进」→ 断言 ① gate 基线用的是最新 origin/develop ② push 失败时 PR 不被关闭 ③ 恢复后可成功推送。

## 证据

- 本次 raw-20261207T095916Z 收口实测：pr-merge 输出 `! [rejected] develop -> develop (non-fast-forward)`，但此前已打印 `merge committed. Closing PR #4990` 且 PR #4990 状态 CLOSED；随后需 `git reset --hard origin/develop` 重跑 pr-create/pr-merge 才成功（最终 develop=3f3f5c4bd）。
- `develop-push attempt` 只能重试 push，不能解决 behind，`remote_rejected` 后无内建 reconcile。

## 边界

- 不改变「develop 只接受受控合并/推送」的既有约束；不引入 waiver。
- 允许把「本地 develop 自动 ff 到 origin」作为合并前置（属受控同步，不是手工改 protected ref）。

> **Freely 治理**：这是 raw issue `raw-20261208T050226Z`。实现前请用 `wt-create --raw-key 20261208T050226Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T065306Z
- source: system
- event: promote_finalized
- children: ["I-20261208T050226Z-A"]

拆解为以下任务:
1. [I-20261208T050226Z-A](will-be-updated)
