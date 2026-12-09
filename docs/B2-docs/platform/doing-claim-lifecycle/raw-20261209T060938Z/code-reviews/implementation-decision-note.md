# Implementation Decision Note — I-20261209T060938Z-A

- issue_id: I-20261209T060938Z-A
- issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/issues/I-20261209T060938Z-A.md

## Implementation Decision Note

- decision: 在 `platform-adapter.py` 抽取 `current_session()`，给 `release_doing` 增加 session 归属门（mine 摘牌 / 无记录・异 session 阻塞），新增 `takeover_local_ownership()`（`--human-authorized --reason` 原子重写记录 + 保留平台标签），并让 `doing-abandon` 先判归属再释放。
- why_this: `release_doing` 目前无条件摘牌，是抢夺口子；身份归一为 session 是全局唯一且稳定注入的判据，最小改动即可堵住误抢，且不破坏 claim 只读决策语义。
- alternatives_considered: 「无条件释放 + 独立 takeover 命令」——未堵住现有 `release-doing` 口子；「超时自动回收」——需 issue 操作日志 API，超出本 issue scope。
- boundary_non_goals: 不实现超时回收；不删对方 branch/worktree/PR；device/agent/harness 仍只作信息字段；不改 claim_doing / wt_claim_decision 的判断。
- residual_risk: 裸 shell 无 session 注入时空+空视为 mine（重启仍同 session）；真机由 runtime 注入 session 后，restart=新 session 即可兜底「乱认领」。release_doing 输出新增 decision 字段，调用方仍只读 `failures` 判 rc，兼容。