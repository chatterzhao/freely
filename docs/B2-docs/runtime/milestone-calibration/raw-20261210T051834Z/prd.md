# PRD: 存量 milestone 队列校准

## Goal
让 milestones.md 中「有本地完成证据但缺 completed_issues 索引」的存量漂移被一次性修正，且工具可重复执行。

## 方案
`milestone-calibrate.py`：--dry-run 审计报告（按 key + 证据路径）、--apply 幂等写入、--key 单点校准。仅对 phase_state=completed 且 platform_state=closed 的 I-* 补索引；其余标 uncertain 只报告。

## Dev-Loop Handoff
- 改动面：校准脚本 + milestones.md 数据修正 + 报告。
- pre-tests：dry-run 报告 / 已知实例修正 / 幂等。
