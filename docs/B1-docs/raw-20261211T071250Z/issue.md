---
schema_version: '1'
local_id: raw-20261211T071250Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T071250Z-A
platform_ids:
  gitee:
    issue_id: IL24QN
    url: https://gitee.com/zhaoquan/freely/issues/IL24QN
    synced_at: ''
  github:
    issue_id: '5383'
    url: https://github.com/chatterzhao/freely/issues/5383
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T07:12:50Z'
updated_at: '2026-12-11T15:38:16+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T07:45:00Z'
closeout_note: ''
severity: P1
---

# fix: pr-merge 打包因 commands.md 缺 allowlist 中止

## 现象
pr-merge-guarded 成功合并 develop 并推送双平台后，install-state refresh 阶段执行 freely-package 失败：
[runtime-file-parity] runtime-referenced file missing from package allowlist: docs/system/workspace/commands.md
[runtime-file-parity] 1 undeclared runtime file(s) - packaging aborted
[MERGE-GUARD] warning: install-state refresh failed; run freely-package --version auto --activate

## 复现
在任意 fix 分支完成 pr-merge-guarded develop <branch>（本轮 raw-20261210T135849Z，develop 958786007 实测）。

## 根因
运行时入口引用 docs/system/workspace/commands.md 作为运行时文件，但 docs/system/workspace/package-allowlist.txt 未显式声明该路径，runtime-file-parity 门禁拒绝打包。

## 影响
每次合并后打包版本不更新，dogfood 自举用的 packaged install state 停留在旧版本；merge 本身成功但发布链路静默降级。

## 修复方案
把 commands.md 加入 package-allowlist.txt（或修正 runtime-file-parity 真源扫描，使公开契约文档不再被误判），使 install-state refresh 在 pr-merge 后成功。

> **Freely 治理**：这是 raw issue `raw-20261211T071250Z`。实现前请用 `wt-create --raw-key 20261211T071250Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
