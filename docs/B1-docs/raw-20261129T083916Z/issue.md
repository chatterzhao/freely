---
schema_version: '1'
local_id: raw-20261129T083916Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261129T083916Z-A
platform_ids:
  github:
    issue_id: '4774'
    url: https://github.com/chatterzhao/freely/issues/4774
    synced_at: ''
  gitee:
    issue_id: IKYR4F
    url: https://gitee.com/zhaoquan/freely/issues/IKYR4F
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/issues/I-20261129T083916Z-A.md
last_synced_comment_at:
  github: '2026-11-29T09:42:25Z'
  gitee: '2026-11-29T09:42:25Z'
hash: ''
created_at: '2026-11-29T08:39:16Z'
updated_at: '2026-11-29T09:42:35Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261129T083916Z-A
source_candidate: docs/B1-docs/raw-20261129T083916Z/candidates.md#C-20261129T083916Z-A
completed_at: '2026-11-29T09:42:24Z'
closeout_note: ''
severity: P1
---

# fix: close dropped raw replicas with not-planned semantics and retryable cert

workflow_kind: fix

## fix: close dropped raw replicas with not-planned semantics and retryable cert

| Field | Value |
|-------|-------|
| local_id | `raw-20261129T083916Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/issues/I-20261129T083916Z-A.md` |
| created | 2026-11-29T08:39:16Z |
| updated | 2026-11-29T09:42:35Z |

---

> **Freely 治理**：这是 raw issue `raw-20261129T083916Z`。实现前请用 `wt-create --raw-key 20261129T083916Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## Symptom
Three dropped raw issues remain OPEN on GitHub/Gitee even though local phase_state is dropped:
- raw-20260725T072209Z — GitHub #4075 / Gitee IK3YJ0
- raw-20260807T120649Z — GitHub #4108 / Gitee IK7894
- raw-20261103T063348Z — GitHub #4135 / Gitee IKSKUZ

The strict wrapped close path also hardcodes GitHub close_reason=completed for every raw, so closing these as dropped would record the wrong platform state reason.

## Root cause
- bin/issue-sync.d/cmd-close.sh delegates strict raw closure to raw_lifecycle_effects.close_platforms.
- raw_lifecycle_effects.py invokes platform-adapter close-local-id without a phase-derived reason.
- platform-adapter.py close-local-id CLI hardcodes completed.
- Existing close_dropped already demonstrates the correct not planned semantics, but the normal strict close lane does not use it.

## Atomicity correction
The existing effect is not externally atomic. It may close one platform before the other fails. Its real contract is all-platform-gated certification: return 3 on partial success, keep local platform_state unchanged, and allow an idempotent retry.

## Expected behavior
- dropped raw closes on GitHub with reason not planned; absorbed raw remains completed.
- Only all-platform success writes local platform_state=closed.
- Partial failure returns 3, preserves dropped evidence and local open state, and succeeds on retry.
- The three target replicas close on both platforms and fresh task-source-scan reports no mismatch.

## Acceptance
- Unit/integration tests prove phase-aware reason forwarding, GitHub NOT_PLANNED semantics, partial failure certification, and retry.
- Local phase_state stays dropped with completed_at/closeout_note preserved.
- Six real platform replicas are closed and fresh scan is clean.
- The lane completes B1/B2/RED/GREEN/pre-merge/guarded PR/review/merge/wt-close.
### comment-20261129T094225Z
- source: system
- event: promote_finalized
- children: ["I-20261129T083916Z-A"]

拆解为以下任务:
1. [I-20261129T083916Z-A](will-be-updated)
