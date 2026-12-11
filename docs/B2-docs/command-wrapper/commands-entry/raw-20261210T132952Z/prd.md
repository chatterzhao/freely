# PRD: freely commands 入口可执行性修复

## Goal
让 `freely commands` 在干净 clone 下始终可执行，并把 CLI 入口纳入回归测试，消除「实现模块测试全绿但用户命令不可用」的验证盲区。

## 实现方案
1. `bin/commands` 文件模式由 100644 修正为 100755（`git update-index --chmod=+x`）。
2. `bin/freely` 对 `commands` 的分派改为 `exec bash "$ROOT_DIR/bin/commands" "$@"`，不依赖 exec bit。
3. 新增入口级端到端测试：执行 `freely commands`，断言退出码 0 且输出含 `"total"`。

## Dev-Loop Handoff
RED（修复前 `freely commands` rc=126）→ 实现上述最小改动 → GREEN（入口测试与既有 manifest 测试全绿）→ PR 门禁链。
