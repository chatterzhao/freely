# PRD: Windows Git Bash fresh-clone bootstrap

## Goal

Windows 用户使用 Git Bash 时，fresh clone 后可按 README 直接完成 Freely 初始化、诊断、工位创建和安装激活，不需要手工修补路径、目录、配置类型或系统权限。

## Why Now

当前真实 Windows 环境连续在 init、doctor、feedback、wt-create、package activate 阻断，已影响 Freely 自举开发；继续依赖临时环境变量会掩盖产品缺陷。

## Product Surface

- `bin/freely`、`bin/freely-package`
- `docs/system/workspace/scripts/runtime/freely`
- `docs/system/workspace/scripts/runtime/freely_config.py`
- `docs/system/workspace/scripts/worktree/wt-create`
- `docs/system/workspace/scripts/worktree/worktree_seed.py`
- `docs/system/workspace/scripts/quality/install_state.py`
- `templates/config.toml.example`
- README 与 Windows fresh-clone 测试

## Non-Goals

- 不实现文本编码 helper；由 `raw-20261130T095609Z` 交付。
- 不支持 WSL 作为唯一路径，也不改 Git 分支模型。
- 不关闭 hook、不删除 required seed、不放宽 package containment。
- 不在 symlink 不可用时静默复制 agent-table。

## Non-Negotiables

- `main/develop` 不直接写入或提交。
- 配置修改先备份；TORL 类型必须保留。
- agent-table 保持单一真相；无 symlink 权限时 fail-fast 并给修复指引。
- package 输出必须位于 versions 根内，拒绝逃逸。
- 编码契约消费 `raw-20261130T095609Z`，不重复 ownership。

## Context Pack

- B1：`docs/B1-docs/raw-20261130T073134Z/brainstorms.md`
- 现场证据：init 缺目录、doctor `candidate: unbound variable`、config `PROJECT_ROOT`/`allowed_paths` 错误、wt-create sync/seed 失败、package output outside。
- 依赖：`raw-20261130T095609Z` 的 UTF-8 helper 先合并，随后本分支 restack/merge 上游并复测。
- 现有安装态真源：`install_state.py`；现有 seed 清单：`docs/system/workspace/worktree-seed.toml`。

## Decomposition Tree

1. 路径与 init/config 契约
2. 依赖、symlink 与 sync-tooling 预检
3. package canonical containment 与双 launcher
4. 三平台测试矩阵与文档

## Prototype Path

先在单元测试中固定路径/类型/containment 行为，再跑 `init → doctor → wt-create → package` 集成脚本；真实 Windows Developer Mode 关闭/开启各跑一次。

## Eval Plan

- **Unit**：路径接受/拒绝、TOML list 序列化、变量初始化、canonical containment、launcher 选择。
- **Integration**：fresh temp clone 的 init、doctor、sync-tooling、wt-create、package、install-state-check。
- **End-to-End**：真实 Windows Git Bash fresh clone；macOS/Linux 同链路回归。
- **Real-Environment**：Windows 真机日志，Developer Mode 关闭时 fail-fast，开启时 dev/test seed 与安装命令成功。
- **Failure signal**：任何 locale/path/config 类型错误、静默 sync 失败、危险输出放行、seed 复制回退、安装态 mismatch。
- **Failure handling**：回到 dedicated fix worktree 修复；test-pre-merge 复测；不得在 protected branch 修补。

## Execution Slices

- A1：路径/init/config 单元与实现
- A2：doctor 依赖与 symlink 预检、sync-tooling 显式失败
- A3：package containment 与 Windows launcher
- A4：fresh-clone 集成/E2E/真实 Windows 证据
- A5：README 与回归矩阵

## Revisit Triggers

- `raw-20261130T095609Z` 的 helper 接口或交付状态变化。
- Windows Developer Mode/终端行为变化。
- package 安装根目录或 PATH 策略变化。
- 真机测试发现新的路径表示或权限约束。

## Dev-Loop Handoff

实现前先读 pre-tests 并执行 RED；只修改本 issue 拥有的边界。UTF-8 raw 合并后先 restack，再重新运行完整矩阵。完成后在 test-pre-merge 工位收集 GREEN 证据，再走 guarded PR/review/merge/wt-close。
