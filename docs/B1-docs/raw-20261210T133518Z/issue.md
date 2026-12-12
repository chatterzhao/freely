---
schema_version: '1'
local_id: raw-20261210T133518Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T133518Z-A
platform_ids:
  gitee:
    issue_id: IL1Z8Z
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z8Z
    synced_at: '2026-12-12T16:00:00Z'
  github:
    issue_id: '5344'
    url: https://github.com/chatterzhao/freely/issues/5344
    synced_at: '2026-12-12T16:00:00Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/tooling/command-manifest/raw-20261210T133518Z/issues/I-20261210T133518Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T13:35:18Z'
updated_at: '2026-12-12T08:41:58Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T133518Z-A
source_candidate: ''
completed_at: '2026-12-12T16:10:00Z'
closeout_note: ''
severity: P2
---

# fix: command manifest 覆盖率不足

来源 gitee IL1Z8Z / github #5344。

## 复盘结论
- `test-command-manifest.py::test_AT001` 断言 manifest_count == total、percent==100%、missing==[]；修复前 104/112，缺失 8 个命令的 manifest。
- 除 raw 点名的 `docs` 外，上游新增的 check-stale-artifacts / check-state-file-sources / docs-validate / init-materialize-templates / issue-adopt / meta / milestone-close 同样缺失。
- 补齐 8 份 scaffold manifest（沿用 issue-index.yaml 既有约定），覆盖率恢复 100%；非 audited 命令后续单独审计。
