# PRD: wt-close / freely-package 的 Windows 原生路径契约

## Goal

在 Windows Git Bash 下，Freely 的收尾链路不再因为 MSYS 路径表示（`/d/...`、`/c/...`）
进入原生工具边界而假失败：`wt-close` 能正确读出工位 issue 的 phase_state，
`freely-package` 的 containment 判定在两种路径表示下结果一致。

## Why Now

UTF-8 分支（raw-20261130T095609Z）合并后，`freely wt-close` 被空 phase_state 阻断，
只能手工改路径表示绕过；同一合并链路的 install-state 刷新也报假的
`output outside`。下一台机器的开发（用户即将换电脑）必须开箱可用，不能依赖
“记得改路径写法”。

## Product Surface

- `docs/system/workspace/scripts/worktree/wt-close::_fm_get`（frontmatter 读取）
- `bin/freely-package::_as_native_path` / `refuse_dangerous_output`（containment）
- 测试证据：`verification/test-evidence/acceptance-{1,2,3}.log`

## Non-Goals

- 不改变 phase 语义、不新增收尾捷径、不放宽 containment 的目录约束。
- 不改 git 引用、不触碰 `develop/main`、不引入第二条路径策略。
- POSIX 行为保持不变。

## Non-Negotiables

- MSYS 路径不得直接交给原生 python3 `open()`；文本一律显式 UTF-8 解码。
- 路径比较前必须统一规范表示（`cygpath -m`；无 cygpath 时透传）。
- 不削弱任何门禁；不新增环境变量豁免。
- 敏感令牌不进入日志或证据文件。

## Context Pack

- B1：`docs/B1-docs/raw-20261201T042749Z/brainstorms.md`、`candidates.md`
- 现场 RED：`verification/test-evidence/acceptance-3.log`
- 同族契约：`runtime/freely abs_path_or_fail` 接受盘符绝对路径（UTF-8 分支已合并）

## Decomposition Tree

1. `_fm_get` 改为 stdin 喂字节 + 显式 UTF-8 解码
2. `freely-package` 统一规范化路径后比较并赋值 OUTPUT
3. 修复前/后对照证据 + 真实现场复跑

## Prototype Path

先从原始错误抽取两段函数体，做修复前（RED）/修复后（GREEN）函数级对照，
再以真实 `freely wt-close` 与合并收尾作为 End-to-End 证明。

## Eval Plan

- **Unit**：抽取 `_fm_get` 与 containment 函数体，在 MSYS 路径输入下 RED→GREEN。
- **Integration**：真实 `freely wt-close` 的 phase_state 读取与 install-state 刷新。
- **End-to-End**：Windows Git Bash 全程不设置路径表示覆盖。
- **Real-Environment**：Windows 10 19045 + Git Bash，真机复跑。
- **Failure signal**：phase_state 读出为空、`output outside` 假错误、代码页乱码。
- **Failure handling**：回到本工位修复，不用路径表示覆盖或环境变量豁免。

## Execution Slices

- B1：B1 预研（brainstorms + candidate）
- B2：I-* issue + prd + pre-tests + tasks
- B3：RED 对照证据（acceptance-1/2）
- B4：实现两处修复
- B5：真实现场 GREEN（acceptance-3）+ test-gate
- B6：guarded PR/review/merge → wt-close 真机收尾

## Revisit Triggers

- 其他入口再次把 MSYS 路径传给原生 python3。
- cygpath 行为在两个方向（POSIX↔原生）出现新边界。
- Windows 路径长/短名或 UNC 路径进入 containment 判定。
