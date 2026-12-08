---
schema_version: '1'
local_id: raw-20261104T080040Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080040Z-A
platform_ids:
  gitee:
    issue_id: IKSWAY
    url: https://gitee.com/zhaoquan/freely/issues/IKSWAY
    synced_at: ''
  github:
    issue_id: '4168'
    url: https://github.com/chatterzhao/freely/issues/4168
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/tooling/stale-artifact-cleanup/raw-20261104T080040Z/issues/I-20261104T080040Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-04T08:00:40Z'
updated_at: '2026-12-08T22:39:30+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261104T080040Z-A
source_candidate: ''
completed_at: '2026-12-08T14:50:00Z'
closeout_note: ''
---

# chore: 清理遗留脚本与废弃适配器

## 根因
仓库保留了多个已废弃但仍在版本控制中的脚本与目录，维护者容易改错文件，审计时也无法区分活代码与死代码。

## 证据
- `runtime/task-lifecycle-scan.bak.py`（2,007 行）。
- 全仓 17 处 `DEPRECATED` 标记。
- 废弃的 direct 适配器仍保留。
- `.githooks/` 下 4 个 stale `.sh` 副本（`pre-commit.sh`/`pre-merge-commit.sh`/`pre-push.sh`/`reference-transaction.sh`），与 `docs/system/workspace/hooks/*.sh` 语义不同。

## 影响
- 维护者可能修改死文件，误以为生效。
- 审计与搜索噪音大，真实入口难定位。
- 死副本造成同一门禁两份实现。

## 修复方案
1. 列出全部 `.bak`、`DEPRECATED`、stale 副本，逐个确认是否仍被引用（grep 调用点 + 测试）。
2. 无引用者直接删除；有历史价值者移入 `docs/archive/` 并在 README 标注。
3. 加 lint：新增 `.bak`/`.old` 文件即失败；`DEPRECATED` 必须带清理期限。

## 验收标准
- GREEN：仓库内无 `.bak.py` / `.bak.sh` 残留。
- GREEN：`DEPRECATED` 条目每条都有 owner 与清理期限，无期限者清零。
- GREEN：`.githooks/` 只保留 7 个 wrapper，无 `.sh` 副本。
- GREEN：删除后 552 个测试仍全绿。
