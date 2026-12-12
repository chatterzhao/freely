# PRD: pr-merge PR 生命周期按角色
## Goal
primary=gitee / intake=github 时不误读 verdict、不漏关主仓 PR。
## 方案
从 config 读 primary 平台名，platform-roles 读 primary 远端；verdict 回退/PR号 gh 兜底/close-pr 全部按角色。
## Dev-Loop Handoff
- 改动面：pr-merge-guarded。
- pre-tests：角色解析与硬编码消除断言。
