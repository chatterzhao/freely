---
schema_version: '1'
local_id: raw-20261209T060938Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T060938Z-A
platform_ids:
  github:
    issue_id: '5183'
    url: https://github.com/chatterzhao/freely/issues/5183
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/issues/I-20261209T060938Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T06:09:38Z'
updated_at: '2026-12-09T10:29:24Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: ["I-20261209T060938Z-A"]
source_candidate: docs/B1-docs/raw-20261209T060938Z/candidates.md#C-20261209T060938Z-A
completed_at: '2026-12-09T10:45:00Z'
closeout_note: ''
severity: P2
---

# fix: doing 认领按 session 判归属，release-doing 补校验防抢

## 现象
实现 raw-20261209T023737Z 时，GitHub #5175 上有另一台设备打上的 `doing` 标签。`wt-create` 报"已被其他会话/设备认领"，但给的唯一出路是"如果你确定是**你自己**上一次中断留下的残留 → release-doing"。我照做后，实际把**别人设备的 doing 摘掉了**——等于误抢。真实情况是：人类要求我接管这个本由其他设备在做的 issue（合法的人类授权接管），但机制里没有这条路，才被逼成"伪装成自残留"。

## 根因
1. `release_doing`（platform-adapter.py:1769）虽是 freely 封装（走 `handler.remove_label`，非裸拼 API），但**没有任何归属校验**：不读本地 `.freely/doing-claims/<raw>.json`、不看 session，谁调都能摘别人的 doing → 抢夺口子。
2. `wt_claim_decision` / `wt-create` 在 `platform_claimed` 时**缺一档**：没有区分"别的设备/会话占用" vs "你自己旧残留"，也没有"人类授权接管"入口；引导文案把"跨设备占用"误导成"本机残留"，促使 agent 去 release 抢夺。
3. 本地记录 `device/harness/worktree` 实际写空；但判定身份不需要这些（见下）。

## 期望设计
- 身份只用 **session**（UUID 全局唯一，跨设备/跨会话/跨 agent 不撞）。本地 doing 记录 `session == 当前 session` → 是我的（resume/release 放行）；**没有记录或 session 不同 → 不是我打的 doing = 抢**。
- `release_doing` 内部：先读本地记录按 session 判归属；不是我的 → 默认**阻塞**，打印原因+引导（"这是 X 在占，需等 / 人类授权接管"），不静默摘牌。
- 人类授权接管：`--human-authorized --reason "人类原话"`（可 `--authorized-by <消息/session>`）才放行；记成 **takeover**（from→to+理由），不是 release；**原子 reassign**（不要"先 release 再 claim"，避免竞态与对方本地记录残留）；不删对方 branch/worktree/PR。
- 未来（可后置）：用 issue 操作日志 API（GitHub `GET /repos/{o}/{r}/issues/{n}/timeline` 的 labeled 事件带时间 / Gitee issue 操作日志）取"最后一次打 doing 的时间"，超时（抢了迟迟不做）也可回收——有证据，不是无理由乱抢。
- doing 的本意：防止浪费算力。

## 边界
- 只按 session 判身份；device/agent/harness 仅信息，不进判定。
- 不放宽：无人类授权、无超时证据时，一律不抢。
- 前置：session id 必须由 runtime 稳定注入（当前 `current_session = CODEBUDDY_SESSION_ID / CLAUDE_SESSION_ID`，裸 shell 取空则判不了）。
- 重启 = 新 session，故自己上次崩溃的残留也归入"抢"（正好杜绝"猜是我残留"的乱认领）。

## 验收
- 同 session：resume / release 正常放行。
- 无本地记录或 session 不同：release-doing 默认阻塞并打印原因/引导，不摘牌。
- `--human-authorized --reason`：原子 takeover 放行并审计 from→to，不删对方 branch/worktree。
- 平台读取失败：debt/unknown，不伪造。
- （后续）操作日志超时回收：有证据才可回收。

> **Freely 治理**：这是 raw issue `raw-20261209T060938Z`。实现前请用 `wt-create --raw-key 20261209T060938Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
