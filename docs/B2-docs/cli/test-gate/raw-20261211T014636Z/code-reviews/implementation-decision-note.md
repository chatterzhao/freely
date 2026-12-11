# Implementation Decision Note — I-20261211T014636Z-A

## Decision

在 `cmd_run` 的 `--` 分支用 `printf '%q '` 逐参数重建 `command`，替代 `command="$*"`。

## Rationale

- 保留 argv 边界，复合命令与含空格参数不再被拆分。
- bash 内建，无新依赖；不改 evidence 签名契约。
- `--command` 分支不变，向后兼容。

## Scope

仅 `bin/test-gate` 的 `cmd_run` 参数收集段；新增测试脚本。
