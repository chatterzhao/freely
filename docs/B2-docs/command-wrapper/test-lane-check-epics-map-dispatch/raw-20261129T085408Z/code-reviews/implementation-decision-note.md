# Implementation Decision Note — I-20261129T085408Z-A

- issue_id: I-20261129T085408Z-A

## Implementation Decision Note

- decision: dispatch 增 `test-lane) exec "$SELF_ROOT/bin/test-lane" "$@" ;;` 与 `check-epics-map) exec "$SELF_ROOT/bin/check-epics-map" "$@" ;;`，usage 增两行；新增聚焦回归测试。
- why_this: 两实现已在 bin，仅缺 CLI 接线；沿用 harness-status/projections 的 exec 透传范式，最小且一致。
- alternatives_considered: (1) 改文档指向 bin——与权威入口承诺冲突；(2) 复制实现进 runtime——重复实现；(3) 升级 command_name_contract——超 scope，留后续。
- boundary_non_goals: 不改 bin 行为；不改 fleet-status；不升级契约检查。
- residual_risk: 其它 bin 命令仍可能漏接线，建议后续强化 command_name_contract。
- verdict: pass
