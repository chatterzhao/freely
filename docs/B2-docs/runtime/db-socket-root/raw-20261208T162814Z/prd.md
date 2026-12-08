# PRD: db socket 主仓锚定
## Goal
同一项目的所有 worktree 共用同一 db daemon socket。
## 实现方案
_anchor_project 用 git-common-dir 解析主仓根，_short_hash 基于它。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
