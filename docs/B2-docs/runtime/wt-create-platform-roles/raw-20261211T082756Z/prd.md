# PRD: wt-create 分叉门禁按平台角色

## Goal
让 intake 平台 develop 落后不再阻断 wt-create，同时保留代码远端间真分叉的硬拦截。

## 方案
source platform-roles.sh → freely_platform_code_remotes → 遍历代码远端 fetch develop 并检查一致性。

## Dev-Loop Handoff
- 唯一改动面：wt-create 的 develop 同步块。
- pre-tests 钉住 code remotes 使用与 intake 排除。
