---
issue_id: I-20261209T080840Z-A
issue_path: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/issues/I-20261209T080840Z-A.md
phase_state: in_dev
---
- issue_id: I-20261209T080840Z-A
- issue_path: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/issues/I-20261209T080840Z-A.md
## Implementation Decision Note
- decision: init 工具发现改用 tool-registry-query.py --list（含 overlay 合并）
- why_this: 错误子命令 `_list_tools` 不存在，兜底 grep 只读系统 registry 绕过自定义工具
- alternatives_considered: 扩展 grep 扫 overlay（重复 query 逻辑，反设计）；等 PR2（不满足独立 bug 验收）
- boundary_non_goals: 不改 query 脚本；不改 overlay；不改 PR2 范围
- residual_risk: 低——单行调用替换，复用既有 query overlay 机制
