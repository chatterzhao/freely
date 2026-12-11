# Brainstorms — raw-20261211T082251Z
> 结论：继续，单一 candidate `C-20261211T082251Z-A`。pr-merge 多处硬编码 github，违背 primary=gitee / intake=github 角色配置。
## 0. 设计意图审计
### B0 前置
- pr-merge-guarded:944-952 verdict 回退硬编码 github；:928-934 gh 兜底；:1129 close-pr github。
- platform-roles.sh:freely_platform_primary 返回远端名；平台名需从 config 读。
- 二元决策: **继续（修 bug）**。证据：本仓每次 pr-merge 输出 `[MERGE-GUARD] gitee: skipped`，因 close-pr 硬编码 github 才「成功」关闭；gitee 上的 PR 从未被关。证伪结论：角色模式下入口仓不参与 PR 生命周期，故应按 primary 平台处理。后继：fix 工位改角色解析 → RED/GREEN → PR。
### 锚点
- .freely/config.toml FREELY_PRIMARY_PLATFORM=gitee；pr-merge 硬编码点。
### 判定
**bug**（角色硬编码）。
### 影响面
- docs/system/workspace/scripts/worktree/pr-merge-guarded。
## 1. Brainstorm
- Option A（采用）：从 config 读 primary 平台名，helper 读 primary 远端；verdict/PR号/close-pr 全部按角色。
- Option B（否决）：把所有平台都关一遍——入口仓无 PR，制造无意义访问失败。
## 2. 收敛
采用 Option A；candidate `C-20261211T082251Z-A` 进入 B2。
