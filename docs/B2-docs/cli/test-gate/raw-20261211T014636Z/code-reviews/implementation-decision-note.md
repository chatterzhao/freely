---
issue_id: I-20261211T014636Z-A
issue_path: docs/B2-docs/cli/test-gate/raw-20261211T014636Z/issues/I-20261211T014636Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261211T014636Z-A
- issue_path: docs/B2-docs/cli/test-gate/raw-20261211T014636Z/issues/I-20261211T014636Z-A.md

## Implementation Decision Note

- decision: `cmd_run` 的 `--` 分支用 `printf '%q ' "$@"` 逐参数转义重建 command，替代 `command="$*"`；`--command` 仍优先。
- why_this: 帮助声明 `-- <cmd...>` 可用，必须保真 argv。`%q` 为 bash 内建，无新依赖；复合命令与含空格参数不再被拆分；machine-evidence 契约不变。
- alternatives_considered: B 只 fail-fast 提示改用 --command（能力降级，违背帮助）；C JSON 化交 Python 执行（引入新解析层，与既有 bash 风格不符）。
- boundary_non_goals: 不改 test-evidence.py 字段/签名；不改 --command 既有语义；不处理其他命令的 `--` 转发；不引入新依赖。
- residual_risk: `%q` 重建的字符串依赖 `bash -c` 解释，需显式测试复合命令与含空格参数；已用真实 CLI 验证 rc=0 且 evidence 写入。
