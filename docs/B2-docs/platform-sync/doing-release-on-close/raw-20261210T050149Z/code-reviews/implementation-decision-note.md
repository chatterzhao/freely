---
issue_id: I-20261210T050149Z-A
issue_path: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/issues/I-20261210T050149Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T050149Z-A
- issue_path: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/issues/I-20261210T050149Z-A.md

## Implementation Decision Note

- decision: 在关闭成功路径内部幂等释放 doing；for_close 授权下 no_local_claim 视为 self；Gitee 404 归一化；释放覆盖全部配置平台以清理历史残留。
- why_this: 调用点分散已被历史修复证明会遗漏；关闭动作本身即授权，跨设备无本地 claim 是常态；Gitee 404 语义就是「标签不存在」。
- alternatives_considered: 只在 wt-close/issue-sync 调用点补释放（遗漏）；全平台定时清理脚本（无原子性、治标）。
- boundary_non_goals: 不改 claim_doing 的 primary-only 语义；不改 other_session 显式授权；不做历史残留一次性清理。
- residual_risk: 历史 closed+doing 存量不在本 issue 范围，需另立清理 issue；平台 API 故障按 degraded 记录不阻塞关闭。
