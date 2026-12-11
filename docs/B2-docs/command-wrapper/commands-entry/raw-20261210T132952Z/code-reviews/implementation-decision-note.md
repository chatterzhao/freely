---
issue_id: I-20261210T132952Z-A
issue_path: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T132952Z-A
- issue_path: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md

## Implementation Decision Note

- decision: 同时修正 bin/commands 文件模式（100644→100755）与 bin/freely 的 commands 分派（改为 `exec bash ...`），并新增端到端入口测试。
- why_this: 失效路径有两个——索引中不可执行、调用方式依赖 exec bit；验证盲区是既有测试只 import 实现模块。Option C 一次性关闭三点，改动仍是同一逻辑边界。
- alternatives_considered: 仅 chmod（A）跨平台不稳；仅改调用方式（B）与同类入口不一致且索引模式仍错。
- boundary_non_goals: 不改 manifest 语义/覆盖率口径；不改其它 bin 入口；不处理 gitee 读取失败的 sync-debt。
- residual_risk: bin/freely 其它直接 exec 的入口仍依赖 exec bit；如再发现同类问题另立 raw issue。
