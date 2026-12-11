---
issue_id: I-20261210T083230Z-A
issue_path: docs/B2-docs/cli/init-help-flags/raw-20261210T083230Z/issues/I-20261210T083230Z-A.md
phase_state: completed
---

# Implementation Decision Note: I-20261210T083230Z-A

- issue_id: I-20261210T083230Z-A
- issue_path: docs/B2-docs/cli/init-help-flags/raw-20261210T083230Z/issues/I-20261210T083230Z-A.md
- verdict: pass

## Implementation Decision Note

- decision: 将 cmd_init --help 的 7 行文本改写为覆盖全部实际支持的参数；缺 --intent/--constitution 时用定向报错列出缺失参数，不再调用全局 usage。
- why_this: 用户缺两个参数却收到 70+ 行全局命令清单；help 与实际参数解析不一致，属文档契约缺口。改动为现有行内文本编辑，行数持平，满足 check-runtime-size。
- alternatives_considered: 把 help 抽到独立 bin 脚本（反而增加行数与新文件，且 CLI help 属同一入口语义）；只改 usage()（影响所有命令，越界）。
- boundary_non_goals: 不改其他子命令 help；不改 init 参数解析语义；不提高 runtime 行数预算。
- residual_risk: help 文本与参数解析仍需人工同步；测试以静态断言覆盖当前全部参数，新增参数时需同步更新测试。
