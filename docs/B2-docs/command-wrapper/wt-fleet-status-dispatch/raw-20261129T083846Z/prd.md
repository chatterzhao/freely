# PRD — I-20261129T083846Z-A

## Goal

让文档承诺的 `freely wt-fleet-status` 经 CLI dispatch 可达，透传到 `bin/wt-fleet-status`，并以回归测试钉住。

## 实现方案

1. `docs/system/workspace/scripts/runtime/freely` dispatch case 块，在 `fleet-status) cmd_fleet_status "$@" ;;` 后加 `wt-fleet-status) exec "$SELF_ROOT/bin/wt-fleet-status" "$@" ;;`。
2. usage() 增 `freely wt-fleet-status [--project <abs_path>]`。
3. 新增 `docs/system/workspace/scripts/tests/test-wt-fleet-status-dispatch.py`（AT-001 静态、AT-002 端到端）。

## Dev-Loop Handoff

- 改动：runtime/freely（+2 行）、新增测试脚本。
- RED：AT-001 静态失败、AT-002 返回 unknown command。
- GREEN：两者通过；fleet-status 不变。
- 验收见 `verification/pre-tests.md`。
