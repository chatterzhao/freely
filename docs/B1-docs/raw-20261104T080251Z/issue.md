---
schema_version: '1'
local_id: raw-20261104T080251Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080251Z-A
platform_ids:
  gitee:
    issue_id: IKSWCH
    url: https://gitee.com/zhaoquan/freely/issues/IKSWCH
    synced_at: ''
  github:
    issue_id: '4178'
    url: https://github.com/chatterzhao/freely/issues/4178
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/issues/I-20261104T080251Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-04T08:02:51Z'
updated_at: '2026-12-08T22:13:34+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261104T080251Z-A
source_candidate: ''
completed_at: '2026-12-08T14:20:00Z'
closeout_note: ''
---

# feat: 为 86 个命令建立 manifest 与副作用声明

## 根因
`bin/` 有 86 个入口，但命令契约只覆盖 10 个；命令的副作用边界（会写哪些平台、会关哪些 issue、会改哪些文档）从未被声明，导致跨命令行为不可审计。

## 证据
- `bin/` 86 个入口；`commands.md` 只详细描述 10 个。
- 其余命令的行为只存在于 461/865/877/1292 行脚本的 `usage()` 与内部逻辑。
- 实证事故：`pr-merge-guarded` 的 `_sync_issues_changed_in_merge` 曾按 diff 全量推进生命周期，一次 docs-only 合并误关 13 个无关 open issue（已修为按分支 raw key 过滤，但副作用声明仍缺失）。

## 影响
- 命令行为不可审计，跨命令一致性无保障。
- 同类副作用事故会重复发生。
- 新命令没有必须遵守的契约模板。

## 修复方案
1. 建 `contracts/commands/<name>.yaml`：入参、退出码、平台写、文件写、门禁调用、dry-run、幂等性。
2. `bin/` 改为薄投影，实现放 `scripts/commands/<name>/`。
3. 提供 `freely commands --json` 输出全部 manifest，`usage()` 与 `commands.md` 从 manifest 生成。
4. 加副作用检查：命令实际写入路径必须落在 manifest 声明范围内。

## 验收标准
- GREEN：86/86 入口都有 manifest，`freely commands --coverage` 输出 100%。
- GREEN：`commands.md` 与 `usage()` 由 manifest 生成，无手写正文。
- GREEN：命令实际副作用与 manifest 声明不一致时 CI 失败。
- GREEN：至少 3 个高危命令（merge/create/close）有 dry-run 与副作用清单。
