# Tasks: I-20261130T100418Z-A

- owner_issue: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/issues/I-20261130T100418Z-A.md
- issue_id: I-20261130T100418Z-A
- pre_tests_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/pre-tests.md

## RED
- T1: 新增 `test-example-runtime-parity.py`（6 个 check），以 develop 基线运行确认 AT1–AT6 全红。

## dev
- T2: 升级 `templates/config.toml.example` 补齐 6 个 schema 键与说明。
- T3: 升级 `docs/system/workspace/AGENTS.md.example` 对齐 AGENTS.md H2 与内容锚点，移除 `--repo`。
- T4: 升级 ai-auth 三份槽位配置为运行时 ai-cli 生成的结构，模型名用占位符。
- T5: 升级 `zshrc-aliases.example` 为带槽位绑定的 alias。
- T6: 处理 `.env.example`（改为指向 config.toml.example 的说明，不含伪 TOML）。
- T7: 接线 `bin/test-all` CORE + ci 子集。

## GREEN
- T8: 在 test-pre-merge 工位跑 parity 测试全绿 + `bin/test-all --ci` 回归。

## 收口
- T9: pr-create → 独立 review → pr-merge → wt-close。
