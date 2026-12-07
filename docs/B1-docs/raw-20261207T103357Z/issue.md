---
schema_version: '1'
local_id: raw-20261207T103357Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T103357Z-A
platform_ids:
  github:
    issue_id: '4964'
    url: https://github.com/chatterzhao/freely/issues/4964
    synced_at: ''
  gitee:
    issue_id: IL13PO
    url: https://gitee.com/zhaoquan/freely/issues/IL13PO
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/merge-guard-issue-sync-repo-env/raw-20261207T103357Z/issues/I-20261207T103357Z-A.md
last_synced_comment_at:
  github: '2026-12-07T10:43:45Z'
  gitee: '2026-12-07T10:43:45Z'
hash: ''
created_at: '2026-12-07T10:33:57Z'
updated_at: '2026-12-07T10:51:59Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T103357Z-A
source_candidate: docs/B1-docs/raw-20261207T103357Z/candidates.md#C-20261207T103357Z-A
completed_at: '2026-12-07T10:50:00Z'
closeout_note: ''
severity: P1
---

# fix: pr-merge-guarded 直调 bin/issue-sync 丢失平台 repo 解析致合并假中止

## 现象
吃狗粮合并 raw-20261207T055200Z / raw-20261204T130216Z 时，pr-merge-guarded 的 issue-sync before merge 反复失败：
[raw-lifecycle] close gitee/github: error (platform unreadable: github: github repo unresolved)
[MERGE-GUARD] issue-sync batch <key> failed (rc=1) — merge aborted.
而在同一工位手动执行 `freely issue-sync --project . batch <key>` 成功关闭双平台副本。

## 根因
docs/system/workspace/scripts/worktree/pr-merge-guarded:621 直接调用 "$PWD/bin/issue-sync"，绕过 freely wrapper。GitHubHandler._repo() 用 os.environ.get("FREELY_PLATFORM_REPO") 或 detect_repo()（gh repo view，受网络影响），不读取 GH_REPO；merge-guard 从主仓 cwd 调用时 repo 解析偶发失败，而通过 bin/freely 包装的路径可正常工作。

## 期望
pr-merge-guarded 的 issue-sync 调用应走统一入口（freely issue-sync / 带显式 repo 环境），或在 issue-sync 内为 GitHub 增加 GH_REPO 回退，避免合并因工具链自身的 repo 解析抖动而中止。

## 影响
合并前对账是硬门禁；该问题让已全绿的 PR 反复无法合并，需人工补跑 batch 再重试。

## 证据
- pr-merge-guarded:621 直接调用 bin/issue-sync。
- 同一 key 手动 `freely issue-sync --project . batch <key>` 返回 close complete。
- 两次合并都因该错误中止，重试后才通过。

> **Freely 治理**：这是 raw issue `raw-20261207T103357Z`。实现前请用 `wt-create --raw-key 20261207T103357Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261207T104345Z
- source: system
- event: promote_finalized
- children: ["I-20261207T103357Z-A"]

拆解为以下任务:
1. [I-20261207T103357Z-A](will-be-updated)
