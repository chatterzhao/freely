# PRD: docs-migrate.py CLI 入口补齐

## Goal
恢复已交付能力的命令行可达性：`bin/docs` + `freely docs` 薄转发到既有实现。

## 实现方案
1. 新增 `bin/docs`（薄封装）。
2. `bin/freely` 增加一行派发。

## Dev-Loop Handoff
测试先行：`test-docs-migrate-cli-entry.py` 覆盖 3 条 AT；RED→dev→GREEN。
