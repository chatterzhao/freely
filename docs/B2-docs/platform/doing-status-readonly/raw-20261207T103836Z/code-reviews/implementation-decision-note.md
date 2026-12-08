---
issue_id: I-20261207T103836Z-A
issue_path: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/issues/I-20261207T103836Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261207T103836Z-A
- issue_path: docs/B2-docs/platform/doing-status-readonly/raw-20261207T103836Z/issues/I-20261207T103836Z-A.md
## Implementation Decision Note
- decision: doing-status 只读层 + 本地归属 + handoff/abandon + 检查点替换（wt-claim-decision）。
- why_this: 查状态不再占坑；同机多 session 用可靠环境变量识别；平台 doing 仍是跨设备真源。
- alternatives_considered: 伪造 self/other 识别（003924Z 已裁决否决）；引入云真源（raw 边界否决）。
- boundary_non_goals: 不改 doing 语义；不引入云真源；不绕过门禁；不改 wt-create 参数。
- residual_risk: 本地归属与平台 doing 的检查-写入间有 TOCTOU 窗口，沿用线上 doing 最终一致（raw 接受）。
