# PRD — init 平台角色推导

## Goal
init 依据 origin 设定平台角色，配置注释与生成逻辑单一底稿。

## 实现方案
common.sh detect_repo_platform_roles → freely init 写入 → example 注释 → init-toml 模板复制。

## Dev-Loop Handoff
- owner: I-20261209T065642Z-A
- RED: 基线探测函数缺失
- GREEN: 单测通过
