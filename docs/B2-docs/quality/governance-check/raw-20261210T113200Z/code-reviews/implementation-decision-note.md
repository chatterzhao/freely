---
issue_id: I-20261210T113200Z-A
issue_path: docs/B2-docs/quality/governance-check/raw-20261210T113200Z/issues/I-20261210T113200Z-A.md
phase_state: completed
---

- issue_id: I-20261210T113200Z-A

## Implementation Decision Note

- decision: 在 governance-check 顶部加入带 BEGIN/END 标记的 rg compat shim；仅当 `command -v rg` 失败时用 grep -E/-F 兜底 16 处存在性检查。
- why_this: 检查设计（字段存在性）正确，故障在工具可用性；本机 rg 缺失时 16 处 `|| fail` 把工具缺失误判为字段缺失（6884 条误报）。shim 保持检查字段与 fail 语义完全不变。
- alternatives_considered: (1) 仅 exit 2 明确报错——环境仍无法自检，不如 grep 兜底；(2) 16 处全部改写 grep——改动面大、正则语义差异风险高，否决。
- boundary_non_goals: 不改检查清单、fail 文案语义、门槛；不改其它脚本；不改 CROSS_PLATFORM_CONTRACT；不引入新依赖。
- residual_risk: grep -E 与 ripgrep 正则语法不完全等价；本脚本实际用法仅简单模式（已由测试 S5/E3 覆盖），风险可控。
