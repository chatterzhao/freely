# Implementation Decision Note — I-20261129T083846Z-A

- issue_id: I-20261129T083846Z-A

## Implementation Decision Note

- decision: 在 runtime/freely 的 dispatch case 块新增 `wt-fleet-status) exec "$SELF_ROOT/bin/wt-fleet-status" "$@" ;;`，并在 usage() 增一行；新增聚焦回归测试。
- why_this: 实现已在 bin/wt-fleet-status，缺的只是 CLI 接线；沿用 harness-status/projections 的 exec 透传范式最小且一致，`--project` 原样透传，不改 fleet-status。
- alternatives_considered: (1) 改 AGENTS/skills 指向 bin/wt-fleet-status——否决，与权威入口承诺冲突；(2) 在 command_name_contract 增加强制 dispatch 检查——超出本 raw scope，留作后续；(3) 复制实现逻辑进 runtime——否决，重复实现、违背分层。
- boundary_non_goals: 不改 fleet-status 语义；不改文档入口；不升级 command_name_contract。
- residual_risk: 若未来新增其它 bin 命令仍可能漏接线；建议后续用 command_name_contract 强化。
- verdict: pass
