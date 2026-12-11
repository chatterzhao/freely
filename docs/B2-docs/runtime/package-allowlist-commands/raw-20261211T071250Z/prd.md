# PRD: 登记 commands.md 到打包清单

## Goal
让 `pr-merge-guarded` 后的 install-state refresh（freely-package）不再因 commands.md 未登记而中止。

## 方案
在 `docs/system/workspace/package-allowlist.txt` 的框架文档段加入 `docs/system/workspace/commands.md`；不削弱 runtime-file-parity 门禁。

## Dev-Loop Handoff
- 唯一代码/配置改动面为 allowlist 一行。
- pre-tests 定义 RED（清单缺项）→ GREEN（登记 + parity）。
