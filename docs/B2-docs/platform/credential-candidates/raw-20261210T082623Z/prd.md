---
issue_id: I-20261210T082623Z-A
phase_state: completed
---

# PRD: 统一凭据候选到 freely_user_env

## Problem
platform_credentials 复制了 POSIX-only 候选，Windows 下 auth 误报。

## Requirements
- R1 候选来源唯一真源。
- R2 Windows APPDATA 单测 RED→GREEN。
- R3 POSIX auth 行为不变。

## Non-goals
不改查找顺序、不改 token 解析、不输出 token 值。

## Acceptance
verification/pre-tests.md AT-001。
