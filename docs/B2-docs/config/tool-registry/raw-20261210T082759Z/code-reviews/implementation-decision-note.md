---
issue_id: I-20261210T082759Z-A
issue_path: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/issues/I-20261210T082759Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T082759Z-A
- issue_path: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/issues/I-20261210T082759Z-A.md

## Implementation Decision Note

- decision: 补 `from pathlib import Path`；query CLI 致命失败统一非零退出 + stderr 诊断；`_slot_base_tool` 返回 python 退出码；`_validate_base_tool_from_slot` 按退出码分「registry query failed」与「naming violation」两类。
- why_this: `--base-tool` 崩溃被 `2>/dev/null` 吞掉后误报成用户命名违规，误导用户改合规 slot；拆失败语义才能让工具错误可见。
- alternatives_considered: 只补 import（仍保留遮蔽）；移除 --base-tool 分支（回退 registry 驱动解析）。均否决。
- boundary_non_goals: 不改 registry / slot 目录格式 / auth / resolve_base_tool 解析算法。
- residual_risk: runtime 校验器仍为 shell 实现，依赖子进程退出码语义；后续可考虑把校验下沉到 python resolver。

## Tech Stack Review
- 依赖: python3 (3.11+, `pathlib`/`tomllib` 标准库) + bash；均在运行时已具备，无新增依赖。

## Architecture Check
- 落在既有 `config/tool-registry` 能力域，不跨 loop 边界；不引入循环依赖。

## Acceptance Mapping
- AT-001（补 import）→ T-001
- AT-002（registry 缺失失败信号）→ T-001
- AT-003（已注册工具回归）→ T-001
- AT-004（runtime 拆失败归因）→ T-002
## Review Verdict
- reviewer: reviewer_01
- verdict: pass
- summary: 独立复核 B1 判定与实现边界；AT-001..AT-004 全部 green，失败归因拆分到位，无 scope creep。
