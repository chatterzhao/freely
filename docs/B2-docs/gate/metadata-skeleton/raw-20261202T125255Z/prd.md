# PRD — I-20261202T125255Z-A

## Goal
用脚本生成 B1/B2 骨架并做漂移检查/一键修复，消除手写导致的元数据门禁反复失败。

## Scope
- `bin/meta` + `meta_scaffold.py`：scaffold / check / sync 三类子命令。
- 接入 `freely` 分发（薄投影）。
- 回归测试 `test-meta-scaffold.py`。

## Non-goals
- 不改门禁判定逻辑、不改 CI_CORE、不改存量 1700+ 历史文档。

## Acceptance
见 `verification/pre-tests.md` AT-001/AT-002/AT-003。
