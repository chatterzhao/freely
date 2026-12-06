---
schema_version: '1'
local_id: raw-20261129T083825Z
kind: raw
phase_state: proposed
absorbed_into: ''
platform_ids:
  github:
    issue_id: '4772'
    url: https://github.com/chatterzhao/freely/issues/4772
    synced_at: ''
  gitee:
    issue_id: IKYR34
    url: https://gitee.com/zhaoquan/freely/issues/IKYR34
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-29T08:38:25Z'
updated_at: '2026-12-07T01:09:06+08:00'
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

# fix: manual review should not consume ACP round budget

workflow_kind: fix

## fix: manual review should not consume ACP round budget

| Field | Value |
|-------|-------|
| local_id | `raw-20261129T083825Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-29T08:38:25Z |
| updated | 2026-11-29T08:38:25Z |

---

> **Freely 治理**：这是 raw issue `raw-20261129T083825Z`。实现前请用 `wt-create --raw-key 20261129T083825Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## Symptom
Owner-lane pr-review-guarded always falls back to manual_required when no delegated reviewer session exists, but review-session.env ROUND is still incremented and MAX_ROUNDS is enforced before the manual branch. The fourth invocation exits 2 with no wrapped resolution path. Dropped docs-only closeout necessarily uses manual review in this environment, so every such lane can be blocked at closeout.

## Evidence
- docs/system/workspace/scripts/worktree/pr-review-guarded:511-548 increments/checks the round unconditionally.
- The same script reaches _review_verdict=manual_required at the ACP-unavailable branch only after that gate.
- .workbuddy/memory/2026-11-29.md records the first real occurrence; the previously recorded raw-20261129T081728Z is no longer open or materialized locally, while the source defect remains present on develop.

## Expected behavior
ACP round accounting and MAX_ROUNDS escalation apply only when an independent ACP reviewer actually runs. Manual review must not create or advance ACP session state and must remain able to read a documented manual verdict without an artificial fourth-call block.

## Acceptance
- Repeated manual review invocations do not increment ROUND or hit the ACP max-round gate.
- ACP review still increments rounds and escalates after the configured maximum.
- Existing review-session.env state is preserved or ignored safely in manual mode.
- Regression tests cover fresh and stale ACP session files plus the ACP path.
