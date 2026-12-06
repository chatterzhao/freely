# PRD — wt-create doing 认领失败静默退出（rc=3 / rc=1）

## Goal

让 `wt-create` 的 doing 认领结果在 `set -euo pipefail` 下被正确处理：
- rc=3（他人/自己残留 doing）→ 打印可操作提示块并稳定拒绝，不静默退出。
- rc=1（平台不可读/degraded）→ 打印提示并继续建工位，符合「读失败是债不是事实」。

## 背景

`platform-adapter.py claim-doing` 的退出码契约是 0=acquired、3=claimed、1=degraded。
`wt-create` 用 `_claim_out="$(...)"; _claim_rc=$?` 读取结果，`set -e` 下赋值语句继承命令替换退出码，
rc=3/rc=1 都会在 `if` 之前中止脚本，两个分支成为死代码。

## 实现方案

1. `docs/system/workspace/scripts/worktree/wt-create` 认领段：
   - `_claim_rc=0` 初始化；
   - `_claim_out="$(...)" || _claim_rc=$?`；
   - rc=3 提示块补充恢复命令（`release-doing` / `freely wt-close`）与 self/other 不可判别说明；
   - rc=1 else 分支保持提示 + 不阻塞。
2. 新增 `docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py`：
   - 从真实脚本提取认领段执行；
   - 桩 `python3` 模拟 rc=0/1/3；
   - 断言提示文本、退出码、是否继续。
3. `bin/test-all` CORE/CI_CORE 登记新测试。
4. `docs/system/workspace/commands.md` wt-create 封装步骤补 doing 认领一行。

## Dev-Loop Handoff

- 先跑新测试确认 RED（rc=3 无提示、rc=1 静默中止）。
- 再改 wt-create，跑新测试与既有 `test-wt-create-doing-claim.py`、`test-command-lifecycle-wt-create.py`。
- 不修改 `platform-adapter.py` 的 claim/release 返回值契约。
