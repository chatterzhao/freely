---
issue_id: I-20261210T082712Z-A
issue_path: docs/B2-docs/cli/init-ai-param/raw-20261210T082712Z/issues/I-20261210T082712Z-A.md
phase_state: completed
---

# Implementation Decision Note: I-20261210T082712Z-A

- issue_id: I-20261210T082712Z-A
- issue_path: docs/B2-docs/cli/init-ai-param/raw-20261210T082712Z/issues/I-20261210T082712Z-A.md
- verdict: pass

## Implementation Decision Note

- decision: 删除 init 提示框、重置提示框、项目未初始化缺参提示、ensure_runtime_workcell_initialized_for_launch 内部自调用中的 `--ai`，提示统一改用 `--tool-adapter <name>`。
- why_this: `cmd_init` 参数解析器根本没有 `--ai`，内部自调用必然死于 `unknown arg: --ai`，形成自伤路径；提示框宣传一个不存在的参数误导用户。
- alternatives_considered: 给解析器补 `--ai`（扩大 API 面且与现有工具选择机制冲突）；保留但静默忽略（掩盖错误）。
- boundary_non_goals: `parse_ai_spec()` 死代码删除与 config.toml 幂等补齐属独立 candidate，不在本 issue 重复修；runtime 行数门禁在 HEAD 已红，本修复净减 1 行，不抬高预算。
- residual_risk: 无新增运行时行为风险；改动纯为文案/自调用参数移除，RED→GREEN 静态断言已覆盖三处。
