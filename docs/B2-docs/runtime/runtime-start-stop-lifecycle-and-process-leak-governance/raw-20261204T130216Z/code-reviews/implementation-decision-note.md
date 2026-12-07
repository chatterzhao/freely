---
issue_id: I-20261204T130216Z-A
issue_path: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/issues/I-20261204T130216Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261204T130216Z-A
- issue_path: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/issues/I-20261204T130216Z-A.md

## Implementation Decision Note

- decision: 在 `manager_runtime_recover_workers_if_needed` 与 `stop_project_runtime` 的 `local` 声明处集中初始化四个未绑定局部变量（recovered=0；watchdog/dispatcher/supervisor candidates=""）。
- why_this: strict mode 是有意契约，必须保留；声明处初始化一处覆盖所有分支，最小且不改业务逻辑；raw 只点名两个变量，但同函数另两个同类变量不补则 stop 仍崩，无法满足验收。
- alternatives_considered: 关闭 set -u（破坏 fail-fast 契约，否决）；逐点 `${var:-}`（散点易漏，否决）；重构 20K 行 runtime（超范围，否决）。
- boundary_non_goals: 不改门禁/钩子/平台适配器；不处理其它历史 unbound issue；不改 pid 归属校验与终止顺序；不重构 runtime 单文件。
- residual_risk: runtime/freely 历史债务大，未来若新增同类局部变量仍需 B1 定位；本修复只对当前四个变量生效，pre-tests 已逐个钉住。
