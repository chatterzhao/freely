---
issue_id: I-20261209T104357Z-A
issue_path: docs/B2-docs/platform/doing-claims/raw-20261209T104357Z/issues/I-20261209T104357Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T104357Z-A

## Implementation Decision Note

- decision: get_session_id 降级链 + claim_ownership_decision + release_doing 显式授权门禁；handoff 已改绑 session。
- why_this: 平台 doing 是跨设备真相，本地 claims 只辅助；未授权释放等于抢任务。
- alternatives_considered: 只改导语（不解决抢夺）；用 device 判定（raw 边界禁止）。均否决。
- boundary_non_goals: 不放宽门禁；device 仅信息；不改平台标签语义。
- residual_risk: undetermined 默认自己可能同机多 agent 误判，raw 明确接受该折衷。
