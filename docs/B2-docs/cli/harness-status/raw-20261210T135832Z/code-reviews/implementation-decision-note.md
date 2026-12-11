---
issue_id: I-20261210T135832Z-A
issue_path: docs/B2-docs/cli/harness-status/raw-20261210T135832Z/issues/I-20261210T135832Z-A.md
phase_state: in_dev
---

- issue_id: I-20261210T135832Z-A

## Implementation Decision Note

- decision: 在 `bin/freely` 的 `_is_dev` 分支中精确检测 `"$@"` 是否含 `--json`，含则不打印 dev banner；非 json 行为不变。补真实子进程测试覆盖 stdout 可解析、stderr 无 banner、非 json 回归。
- why_this: banner 来自 wrapper 且对所有命令生效；一处条件覆盖所有 `--json` 命令，最小改动闭合机器消费痛点，同时保留人类 dev 提示。
- alternatives_considered: 全局删除 banner（伤及人类提示，否决）；改 harness_status.py（不改 wrapper 无效，且其他命令仍污染，否决）。
- boundary_non_goals: 不改 harness_status.py JSON 生成；不改 platform-adapter；不抬高 check-runtime-size 预算；不删除 dev banner 全局能力。
- residual_risk: `--json` 作为消息参数内容出现时会误抑制 banner；本 CLI 的 `--json` 仅作开关，风险可接受。
