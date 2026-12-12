---
schema_version: '1'
local_id: raw-20261210T082932Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082932Z-A
platform_ids:
  gitee:
    issue_id: IL1WKS
    url: https://gitee.com/zhaoquan/freely/issues/IL1WKS
    synced_at: ''
  github:
    issue_id: '5275'
    url: https://github.com/chatterzhao/freely/issues/5275
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082932Z/issues/I-20261210T082932Z-A.md
last_synced_comment_at:
  github: '2026-12-12T03:46:00Z'
  gitee: '2026-12-12T03:46:00Z'
hash: ''
created_at: '2026-12-10T08:29:32Z'
updated_at: '2026-12-12T04:00:37Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T082932Z-A
source_candidate: ''
completed_at: '2026-12-11T17:41:00Z'
closeout_note: ''
severity: P1
---

# fix: init 把 agent-table 占位符当生效配置；另有三处 slot→base_tool 未走 slot_base_tool.py

## 根因
raw-20261210T082641Z 把模板落地外抽到 bin/init-materialize-templates，cmd_init 以 "$SELF_ROOT/bin/init-materialize-templates" 直接调用；但该文件在 git 中模式是 100644。沙箱 core.fileMode=false 掩盖了问题。

## 影响
干净 clone（core.fileMode=true）下 freely init --auto 会以 126/Permission denied 失败，greenfield bootstrap 再次不可用。与 raw-20261210T132952Z（bin/commands 执行位）同类。

## 修复方案
git update-index --chmod=+x bin/init-materialize-templates 到 100755，或改 bash "$SELF_ROOT/bin/init-materialize-templates" 显式调用。验收：git ls-tree develop 显示 100755 且干净 clone 下 init --auto 不再 Permission denied。

### comment-20261212T034559Z
- source: system
- event: promote_finalized
- children: ["I-20261210T082932Z-A"]

拆解为以下任务:
1. [I-20261210T082932Z-A](will-be-updated)
