---
schema_version: '1'
local_id: raw-20261129T083846Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261129T083846Z-A
platform_ids:
  github:
    issue_id: '4773'
    url: https://github.com/chatterzhao/freely/issues/4773
    synced_at: ''
  gitee:
    issue_id: IKYR39
    url: https://gitee.com/zhaoquan/freely/issues/IKYR39
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/command-wrapper/wt-fleet-status-dispatch/raw-20261129T083846Z/issues/I-20261129T083846Z-A.md
last_synced_comment_at:
  github: '2026-12-06T15:47:47Z'
  gitee: '2026-12-06T15:47:47Z'
hash: ''
created_at: '2026-11-29T08:38:46Z'
updated_at: '2026-12-06T15:47:53Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261129T083846Z-A
source_candidate: ''
completed_at: '2026-12-06T15:47:46Z'
closeout_note: ''
severity: P2
---

# fix: expose the documented wt-fleet-status command

workflow_kind: fix

## fix: expose the documented wt-fleet-status command

| Field | Value |
|-------|-------|
| local_id | `raw-20261129T083846Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-29T08:38:46Z |
| updated | 2026-11-29T08:38:46Z |

---

> **Freely 治理**：这是 raw issue `raw-20261129T083846Z`。实现前请用 `wt-create --raw-key 20261129T083846Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## Symptom
AGENTS.md and multiple canonical skills instruct agents to run freely wt-fleet-status before large refactors, but the CLI dispatcher returns unknown command. The implementation exists as bin/wt-fleet-status and freely fleet-status calls it internally, so the documented public command is unreachable.

## Evidence
- AGENTS.md:106 requires freely wt-fleet-status.
- docs/system/workspace/skills/freely-worktree-hygiene-supervision/SKILL.md and freely-multi-worktree-supervision/SKILL.md repeat the command.
- docs/system/workspace/scripts/runtime/freely:27118-27159 dispatches fleet-status but not wt-fleet-status.
- Reproduced: freely wt-fleet-status --project <root> exits 1 with unknown command; bin/wt-fleet-status --project <root> succeeds.

## Expected behavior
The canonical freely CLI exposes wt-fleet-status with --project and passes through to the project implementation, or the authoritative command docs and skills are corrected to the actual supported entry point. The chosen contract must have a regression test so documentation and dispatch cannot drift again.

## Acceptance
- The documented command works from the repository root and from another cwd with --project.
- Existing freely fleet-status behavior remains unchanged.
- A focused test asserts the public command contract.

### comment-20261206T154746Z
- source: system
- event: promote_finalized
- children: ["I-20261129T083846Z-A"]

拆解为以下任务:
1. [I-20261129T083846Z-A](will-be-updated)
