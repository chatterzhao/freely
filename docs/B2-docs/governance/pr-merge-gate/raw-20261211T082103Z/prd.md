# PRD: pr-merge 无工位路径 fail-closed

## 背景
见 `issues/I-20261211T082103Z-A.md`。

## 用户故事
作为项目所有者，我希望任何合入 develop 的代码都经过本地 dev/test 工位的门禁验证；当工位不存在时，宁可拦截并给出恢复动作，也不要静默合入。

## 需求
### FR-1 统一前置断言
在 `pr-merge-guarded` 主流程中，合并前按 source 分支 raw-key 检查：
- dev 工位：存在且目录有效
- test-pre-merge 工位：存在且目录有效

任一缺失 → 打印结构化错误（含 raw-key、缺失工位、恢复动作）并退出 1。

### FR-2 恢复动作可审计
错误信息必须包含：
- 重建工位的入口（`freely wt-create --raw-key <key>`）
- 重跑测试证据的入口（`freely test-gate run ...`）
- 说明「无本地工位路径不允许绕过门禁」

### FR-3 回归保护
- dev/test 工位均在时，原有 dev↔test 一致性、raw 对账、测试证据承接行为不变。
- 分支名无 raw-key 时跳过新断言（避免误伤非 raw 命名分支）。

## 非目标
- 交接收工模式、merge lane 队列、接手命令。
- 任何 bypass 开关。

## 技术方案
新增 helper `_freely_assert_merge_worktrees`，用 `git worktree list --porcelain` 解析 dev/test 工位；在 local↔remote sync 检查之后、projection integrity gate 之前调用。RED 用静态源码断言 + 行为脚本验证；GREEN 在 test-pre-merge 工位跑同一测试。

## 风险
某 PR 的工位已被合法清理但 PR 仍 open 时会被拦下——这是期望行为：必须通过显式接手能力重建工位后重跑证据，而非默认放行。
