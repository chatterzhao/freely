---
schema_version: '1'
local_id: raw-20261211T073212Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T073212Z-A
platform_ids:
  github:
    issue_id: '5392'
    url: https://github.com/chatterzhao/freely/issues/5392
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/runtime/scan/raw-20261211T073212Z/issues/I-20261211T073212Z-A.md
last_synced_comment_at:
  github: '2026-12-11T07:37:28Z'
hash: ''
created_at: '2026-12-11T07:32:12Z'
updated_at: '2026-12-11T07:58:51Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261211T073212Z-A
source_candidate: ''
completed_at: '2026-12-11T07:39:00Z'
closeout_note: ''
severity: P2
---

# fix: doing 标签排除未覆盖远端分支/已有 PR 场景，导致重复开工与 git 分叉

## 现象
scan 默认按平台 `doing` label 排除他人任务，但以下场景仍会被当作未领取任务重复开工：
1. 他人已创建 fix 分支并开了 PR，但平台 issue 未打 `doing` label（或 label 已随 completion 移除而 PR 仍 open）；
2. 本地已有该 raw key 的 worktree/doing-claim，但另一设备/会话又建了同名分支并 push，形成分叉；
3. 并发合并上游 develop 时，pr-create 反复 rebase/merge 使 test-gate 证据（LAST_TESTED_COMMIT/EVIDENCE_HEAD）即刻失效，需反复重跑。

## 真实案例
raw-20261210T111642Z：本地按 scan 领取并完整走完 B1→B2→RED→dev→GREEN→test-gate 后，pr-create 发现已有 gitee#320 / github#5305（head.sha 本地不存在），远端分支 295d0c2f 含等价实现；随后 develop 已在 715aa50fe 合并该 fix。本地重复工位只能备份后手工清理，closeout gate 因两版 B2 路径不一致（git-worktree/task-scan-dispatch vs runtime/command-dispatch）报 I-* MISSING 而无法走 wt-close。

## 期望
1. scan 领取前除平台 doing label 外，还要检查远端 fix/feature 分支与 open PR（按 branch/head.sha/ownership），命中则本地打 doing 标记并排除，不重复 wt-create。
2. doing 标记应本地可审计（本地 scan 记录字段或 doing-claims 记录），并支持『已有 PR 但未合并』状态。
3. 对已合并上游的重复工位，wt-close 应能识别『等价实现已落盘 develop』并正常收口，无需 --force，也不因两版 B2 路径不一致误判 I-* 丢失。

> **Freely 治理**：这是 raw issue `raw-20261211T073212Z`。实现前请用 `wt-create --raw-key 20261211T073212Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261211T073724Z
- source: system
- event: promote_finalized
- children: ["I-20261211T073212Z-A"]

拆解为以下任务:
1. [I-20261211T073212Z-A](will-be-updated)
