# Brainstorms — raw-20261211T082756Z

> 结论：继续，单一 candidate `C-20261211T082756Z-A`。wt-create 的分叉门禁把 intake 平台 develop 落后误判为分叉。

## 0. 设计意图审计
### B0 前置
- `wt-create:1067-1075` 硬编码 fetch github/origin develop 并比较。
- `platform-roles.sh:freely_platform_code_remotes` 按 primary 只返回代码远端（当前 origin）。
- 二元决策: **继续（修 bug）**。证据：实测 pr-merge 只推 origin（code remotes=primary），github/develop 落后即被 wt-create 拦截；git remote 配置中 github 为 intake。证伪结论：若 github 确为代码远端，platform-roles 应返回它——但 helper 实测只返回 origin，故属门禁口径错误。后继：fix 工位改用 code remotes → RED/GREEN → PR。
### 锚点
- `platform-roles.sh` 的 code remotes 定义；`wt-create` 硬编码比较。
### 判定
**bug**（门禁口径错误）：分叉检查应只比代码远端。
### 影响面
- `docs/system/workspace/scripts/worktree/wt-create`。

## 1. Brainstorm
- Option A（采用）：用 freely_platform_code_remotes 取代码远端，仅在其间检查一致性。
- Option B（否决）：让 pr-merge 强推 intake 平台——违背平台角色定义。

## 2. 收敛
采用 Option A；candidate `C-20261211T082756Z-A` 进入 B2。
