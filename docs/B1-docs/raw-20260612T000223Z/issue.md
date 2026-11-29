---
kind: raw
local_id: raw-20260612T000223Z
priority: P1
phase_state: dropped
absorbed_into: ''
completed_at: '2026-11-28T12:46:40Z'
closeout_note: '伞形 epic 不单独推进：诉求已被子 story 覆盖（a2a/handoff、a2a/message-delivery、agent-instance-id、task-field-validation、task-role-required、protocol-health、reviewer-agent 等 prd + runtime/a2a/* 代码实证）。历史物化产物 I-20260612T000223Z-A（docs/B2-docs/a2a/handoff/raw-20260612T000223Z/issues/issues/）停留于 done_b2_ibm，作为物化证据保留、不再驱动实现；absorbed_into 已清空以避免「dropped 仍声称被吸收」的双重语义。判定见本目录 brainstorms.md。'
source: platform
created_at: '2026-06-12T00:02:23Z'
title: A2A 协议替换 Freely Handoff 架构重构
platform_ids:
  github:
    issue_id: '2553'
    url: https://github.com/chatterzhao/freely/issues/2553
    synced_at: ''
primary_platform: github
updated_at: '2026-06-17T00:23:40Z'
platform_state: closed
---

## 摘要

用 A2A (Agent-to-Agent) 协议替换 Freely 原有的 Handoff 机制。
