---
schema_version: '1'
local_id: raw-20261207T103357Z
kind: raw
phase_state: proposed
absorbed_into: ''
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
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-07T10:33:57Z'
updated_at: '2026-12-07T10:37:48Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: ''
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
