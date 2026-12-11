# PRD: milestone-close 执行位
## Goal
新 checkout 中 `freely milestone-close` 可用。
## 实现方案
1. git update-index --chmod=+x bin/milestone-close 并提交。
2. bin/freely 中 milestone-close 分发改 `exec bash "$ROOT_DIR/bin/milestone-close"`。
## Dev-Loop Handoff
RED: 测试断言 index mode 100755 + wrapper bash 调用；基线 FAIL。GREEN: 修复后 PASS。
