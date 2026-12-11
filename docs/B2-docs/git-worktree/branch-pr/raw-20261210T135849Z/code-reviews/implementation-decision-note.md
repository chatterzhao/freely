---
issue_id: I-20261210T135849Z-A
issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/issues/I-20261210T135849Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T135849Z-A
- issue_path: docs/B2-docs/git-worktree/branch-pr/raw-20261210T135849Z/issues/I-20261210T135849Z-A.md

## Implementation Decision Note

- decision: 用 `while/case` 解析 `--title/--body/--base` 及等号形式，位置参数回退填充 title/body/base，默认值不变，flags 优先。
- why_this: 让实现对齐已发布的公开契约（commands.md:120 + 脚本头 :8），保留位置参数向后兼容；改动集中，RED/GREEN 可精确验证；不改下游门禁与 adapter。
- alternatives_considered: B 只改帮助为位置参数（破坏公开契约，已有调用失效）；C 引入 getopts（不支持长选项，徒增复杂度与跨平台风险）。
- boundary_non_goals: 不改 commands.md；不改 platform-adapter/guarded-pr-update；不处理其他 guarded 命令的同类问题；不引入 getopts。
- residual_risk: 解析循环约 20 行，需用 check-cross-platform 确认无 bash 反模式；flags 与位置参数同时存在时以 flags 为准，需在测试中钉住该优先级。
