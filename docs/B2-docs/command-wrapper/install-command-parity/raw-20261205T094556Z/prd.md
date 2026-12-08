# PRD — raw-20261205T094556Z

## Goal

让 `freely-package` 在 MSYS 大环境下仍能产出无缓存的安装包，并且清理失败不再被静默吞掉。

## Scope

- `bin/freely-package`：缓存目录删除改为逐项执行，失败可见。
- `docs/system/workspace/scripts/tests/test-obs-ops-backlog.py`：注入大环境变量的回归用例，保留原卫生断言。

## Non-goals

- 不改 allowlist 与复制语义。
- 不放宽任何卫生断言。
- 不处理 `deploy-skills` 的 `xargs` 同族现象（归 raw-20261204T115635Z）。

## Acceptance

见 `verification/pre-tests.md` AT-101 / AT-102 / AT-103 / AT-201。
