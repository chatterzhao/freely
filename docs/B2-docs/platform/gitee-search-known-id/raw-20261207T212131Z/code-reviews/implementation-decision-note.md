---
issue_id: I-20261207T212131Z-A
issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/issues/I-20261207T212131Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261207T212131Z-A
- issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261207T212131Z/issues/I-20261207T212131Z-A.md
## Implementation Decision Note
- decision: 用本地 platform_ids 直查（fetch_issue）替代全量枚举；无记录回退原路径。
- why_this: 已知 id 一次 fetch，网络抖动下不再 20 页 × 15s 卡死；语义不变。
- alternatives_considered: 只缩短 timeout（破坏读取完整性，否决）；去掉重试（掩盖抖动，否决）。
- boundary_non_goals: 不改 missing/unknown 语义；不改 Gitee 全量枚举兜底。
- residual_risk: 本地 platform_ids 过期时会回退全量 search，属安全降级。
