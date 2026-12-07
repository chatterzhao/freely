# PRD: freely-package 缺 tool-boundary-bootstrap 兜底

## Goal
让「未 set-tool/init 的机器」也能成功打包：缺 `.freely/tool-boundary-bootstrap.md` 时生成占位并
给可操作告警，install-state refresh 不再被静默阻断，同时保留对未知缺失的 fail-closed。

## 背景
- allowlist 声明该文件为输入（owner runtime-maintainer）；文件 gitignored、仅 init 生成。
- seed `required=false`，全新机器没有它。
- 结果：打包/install-state refresh abort，错误无修复命令。

## 实现方案
1. `bin/freely-package` 定义已知生成物白名单（当前 = `.freely/tool-boundary-bootstrap.md`）。
2. 复制循环文件缺失分支：若命中白名单 → 生成占位文件 + WARNING + 计入成功；否则照旧 abort。
3. 新增回归测试覆盖「生成占位」与「未知缺失仍 abort」。

## 非目标
- 不复制 runtime 生成逻辑；不改 allowlist/seed；不改 .githooks。

## Dev-Loop Handoff
- RED：新回归测试在未修改的 freely-package 上失败（打包 abort，无占位/无 WARNING）。
- 实现 T-001/T-002。
- GREEN：新测试 PASS；既有 `test-worktree-seed-package-parity` 仍 PASS。
