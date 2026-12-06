# Implementation Decision Note — I-20261206T003924Z-A

## Implementation Decision Note

- decision: 在 `wt-create` 认领段用 `_claim_rc=0` + `_claim_out="$(...)" || _claim_rc=$?` 捕获退出码，使 rc=3 / rc=1 分支可达；rc=3 提示块补充 `release-doing` / `wt-close` 恢复命令与 self/other 不可判别说明。
- why_this: `set -e` 下命令替换赋值会继承子命令退出码，导致既有分支成为死代码。最小 shell 语义修复即可恢复设计意图，且不改动 `platform-adapter` 的契约。
- alternatives:
  - 整段 `set +e`：扩大 errexit 失效范围，可能吞掉后续真实错误。
  - `if _claim_out="$(...)"; then ...`：可行但可读性差，且仍需初始化 rc。
  - `doing/<device>` 归属协议：超出本 issue 目标，留作后续独立 raw。
- boundary: 不改 claim/release 返回契约；不引入新标签协议；不改 resume/参数语义；不放宽 doing 门禁。
- residual_risk: 纯 `doing` label 无法区分“自己的中断残留”和“他人占位”，只能靠提示与恢复命令兜底；若持有者误释放他人占位，仍可能重复劳动（已知限制，需后续协议解决）。
