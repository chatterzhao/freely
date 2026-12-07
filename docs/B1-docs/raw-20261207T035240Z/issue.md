---
schema_version: '1'
local_id: raw-20261207T035240Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T035240Z-A
platform_ids:
  github:
    issue_id: '4917'
    url: https://github.com/chatterzhao/freely/issues/4917
    synced_at: ''
  gitee:
    issue_id: IL0YCZ
    url: https://gitee.com/zhaoquan/freely/issues/IL0YCZ
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/pretests-gate-merge-scope/raw-20261207T035240Z/issues/I-20261207T035240Z-A.md
last_synced_comment_at:
  github: '2026-12-07T04:09:23Z'
  gitee: '2026-12-07T04:09:23Z'
hash: ''
created_at: '2026-12-07T03:52:41Z'
updated_at: '2026-12-07T04:09:30Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T035240Z-A
source_candidate: ''
completed_at: '2026-12-07T04:09:22Z'
closeout_note: ''
severity: P2
---

# fix: pre-commit pretests-gate 误扫外源 develop 债务阻断 merge

workflow_kind: fix

## fix: pre-commit pretests-gate 误扫外源 develop 债务阻断 merge

| Field | Value |
|-------|-------|
| local_id | `raw-20261207T035240Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-07T03:52:41Z |
| updated | 2026-12-07T03:52:41Z |

---

> **Freely 治理**：这是 raw issue `raw-20261207T035240Z`。实现前请用 `wt-create --raw-key 20261207T035240Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
fix/raw-20261201T064305Z 执行 pr-create-guarded 时，因 origin/develop 前移（daemon-stop-unbound 合并 f5c1ee507）触发 merge；冲突解决后 git commit 被 pre-commit.sh 的 pretests-gate --staged-only 阻断。

## 阻塞证据
报错指向 develop 侧他人 issue，非本分支：
- docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/verification/pre-tests.md: section 'Unit'/'Integration'/'End-to-End' has no concrete test tasks（title-only）

该 raw-20261130T135652Z 已 phase_state=completed 并随 f5c1ee507 进入 develop，但 pre-tests.md 三个分层节没有编号任务。

## 根因（两层）
1. 门禁缺口：pr-merge-guarded 允许「completed + pre-tests 分层节无具体任务」的 issue 合入 develop。
2. 误伤机制：feature worktree 完成 merge（git commit 完成冲突）走 pre-commit 而非 pre-merge-commit，pretests-gate --staged-only 重扫整个 staged 树，把外源历史债务判为本分支阻断。

## 建议
- pretests-gate --staged-only 只校验「本分支相对 merge-base 新增/修改的 issue 文档」，非整个 merge 带入内容；或非 protected 分支的合并完成应走 pre-merge-commit 语义。
- pr-merge-guarded 在收口 completed 前对 pre-tests.md 全分层节强制『有编号任务或无合法 not_applicable_reason』。

## 复现
在含 raw-20261130T135652Z 的 develop 上新建任意 feature，与 develop 有重叠路径的合并（如 lifecycle/raw_reconciliation.py）时，pr-create 触发 merge 即复现。

### comment-20261207T040922Z
- source: system
- event: promote_finalized
- children: ["I-20261207T035240Z-A"]

拆解为以下任务:
1. [I-20261207T035240Z-A](will-be-updated)
