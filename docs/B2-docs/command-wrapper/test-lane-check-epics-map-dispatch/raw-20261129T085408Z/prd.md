# PRD — I-20261129T085408Z-A

## Goal

让 `freely test-lane`、`freely check-epics-map` 经 CLI dispatch 可达，透传到 bin 实现，并以回归测试钉住。

## 实现方案

1. runtime/freely dispatch 增 `test-lane) exec "$SELF_ROOT/bin/test-lane" "$@" ;;`、`check-epics-map) exec "$SELF_ROOT/bin/check-epics-map" "$@" ;;`。
2. usage() 增 `freely test-lane ...`、`freely check-epics-map [--project <abs_path>]`。
3. 新增 `test-test-lane-check-epics-map-dispatch.py`（AT-001 静态、AT-002 端到端）。

## Dev-Loop Handoff

- 改动：runtime/freely（+3 行）、新增测试脚本。
- RED：AT-001 静态失败、AT-002 unknown command。
- GREEN：两者通过；bin/fleet-status 不变。
- 验收见 `verification/pre-tests.md`。
