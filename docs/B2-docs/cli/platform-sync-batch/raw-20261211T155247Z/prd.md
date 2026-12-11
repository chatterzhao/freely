---
issue_id: I-20261211T155247Z-A
phase_state: in_b2_ibm
---

# PRD: Platform sync batch

## Problem
3 个已 dropped 的 raw 在双平台仍为 open，scan 持续报 platform_close。B1 结论已存在，但 §0 缺少 `raw_closeout_gate.py` 可识别的证据 token，关单被拒绝。

## Users
Freely Manager / 自主 agent：依赖 scan 结果选任务，噪声会导致重复立项或重复认领。

## Requirements
- R1 三份 B1 §0 含二元决策 + 证据 URL + 证伪结论。
- R2 单元测试固化判据，RED→GREEN 可复现。
- R3 平台副本经 `issue-sync close` 对齐，scan 的 platform_close 清零。

## Non-goals
不改 gate 判据、不绕过门禁、不重新打开已 dropped 的 raw。

## Acceptance
见 verification/pre-tests.md AT-001。
