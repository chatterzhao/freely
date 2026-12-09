# Tasks: freely-package 缺 bootstrap 兜底

- issue_id: I-20261130T150738Z-A

## T-001 已知生成物缺失时生成占位并告警
- status: pending
- scope: `bin/freely-package`
- 内容: 增加 `_KNOWN_GENERATED_ALLOWLIST_PATHS` 与 `_write_generated_bootstrap_placeholder`；文件缺失分支命中时生成占位 + WARNING。
- 验收: AT-001 / AT-003

## T-002 回归测试
- status: pending
- scope: `docs/system/workspace/scripts/tests/test-freely-package-generates-missing-bootstrap`
- 内容: 迷你工程缺 bootstrap → rc=0 + 文件 + WARNING；未知缺失 → abort。
- 验收: AT-001 / AT-002

## T-003 RED/GREEN 证据
- status: pending
- scope: `verification/test-evidence/`
- 内容: 记录 RED（打包 abort）与 GREEN（PASS）。更新 issue phase。
- 依赖: T-001, T-002
