# PRD: harness validator overlay 回归测试

- issue_id: I-20261210T083002Z-A
- owner_raw: raw-20261210T083002Z

## 目标
恢复 `bin/test-all` CORE/CI_CORE 已注册但缺失的 `test-harness-validator-overlay.py`，把 harness_config 与 harness_status 的 effective-registry overlay 一致判据固化为回归测试。

## 非目标
- 不改 harness_config.py / harness_status.py 行为（本轮只补测试）。
- 不实现 init 渲染 acp-tool-config.toml（PR2 延后项）。

## 验收标准
1. 测试文件存在且在 bin/test-all 两处注册下可执行。
2. 3 个 acceptance item 全绿，RED→GREEN 有真实证据。
