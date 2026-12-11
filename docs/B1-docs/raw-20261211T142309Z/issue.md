---

schema_version: '1'
local_id: raw-20261211T142309Z
kind: raw
title: "[RAW-20261211T142309Z] fix: gitee-primary 配置下 pr-merge-guarded 多处硬编码 github 致受控合并被阻断"
phase_state: absorbed
platform_state: open
labels:
  - kind/raw
  - severity/p1
absorbed_into: I-20261211T142309Z-A
platform_ids:
  github:
    issue_id: '5456'
    url: https://github.com/chatterzhao/freely/issues/5456
    synced_at: ''
  gitee:
    issue_id: IL28N3
    url: https://gitee.com/zhaoquan/freely/issues/IL28N3
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T14:23:09Z'
updated_at: '2026-12-11T14:40:00Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
---
# [RAW-20261211T142309Z] fix: gitee-primary 配置下 pr-merge-guarded 多处硬编码 github 致受控合并被阻断
<!-- freely-raw-meta: {"schema_version": "1", "local_id": "raw-20261211T142309Z", "kind": "raw", "phase_state": "proposed", "absorbed_into": "", "platform_ids": {}, "primary_platform": "gitee", "canonical_issue_path": "", "last_synced_comment_at": {}, "hash": "", "created_at": "2026-12-11T14:23:09Z", "updated_at": "2026-12-11T14:23:09Z", "intake_id": "", "author": "platform", "channel": "gitee", "session_refs": [], "platform_state": "open", "promoted_children": [], "source_candidate": "", "completed_at": "", "closeout_note": "", "severity": "P1"} -->
<!-- workflow_kind: fix -->

## 现象
按仓库设计配置（FREELY_PRIMARY_PLATFORM=gitee、FREELY_INTAKE_PLATFORMS=github、github push 禁用 DISABLED_GITHUB_PUSH）后，源码只推送 gitee、github 仅作 issue 收集。但 pr-merge-guarded 仍把 github 当权威代码远端，导致受控合并连撞三道门：

1. 前置 fast-forward：pr-merge-guarded 先把本地 develop ff 到 origin/develop；若上游 develop tip 是非受控合并（如跨仓对账 merge，缺少 Freely-Merge-Path receipt），reference-transaction hook 直接拒绝，merge 无法开始。
2. Local↔Remote sync 检查硬编码 git fetch github + refs/remotes/github/<branch>（pr-merge-guarded ~L985-1008）。source 分支只推 gitee 后，github tracking ref 仍是旧 SHA，gate 判「PR 代码 ≠ 本地代码」而阻断；提示里虽列出 origin，但实际只校验 github。
3. raw closeout gate 的 _open_pr_to_develop 只跑 gh pr list --base develop（raw_closeout_gate.py L90-123），完全不查 gitee PR。gitee 上存在指向 develop 的 open PR 时仍判 False；此时若平台副本未关闭即拒绝关单（L254）。而 issue-sync close 本身受该 gate 保护，形成死锁。

## 期望
所有「代码权威远端 / PR / 关单」判定应统一走 platform-roles 解析出的 primary（本例 origin=gitee），intake 平台（github）不得作为代码同步或 PR 存在的唯一依据；ff 前置应能容忍已合入的治理提交。

## 复现
- 配置 gitee 为 primary、github 为 intake，禁用 github push。
- wt-create 后仅推 source 分支到 gitee，执行 freely pr-merge-guarded develop <source>。
- 观察上述三处阻断。

> **Freely 治理**：这是 raw issue `raw-20261211T142309Z`。实现前请用 `wt-create --raw-key 20261211T142309Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
