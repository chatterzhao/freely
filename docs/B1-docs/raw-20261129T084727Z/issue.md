---
schema_version: '1'
local_id: raw-20261129T084727Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261129T084727Z-A
platform_ids:
  github:
    issue_id: '4775'
    url: https://github.com/chatterzhao/freely/issues/4775
    synced_at: ''
  gitee:
    issue_id: IKYR5X
    url: https://gitee.com/zhaoquan/freely/issues/IKYR5X
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/ibm/b2-evidence-ladder-ref/raw-20261129T084727Z/issues/I-20261129T084727Z-A.md
last_synced_comment_at:
  github: '2026-12-07T02:42:13Z'
  gitee: '2026-12-07T02:42:13Z'
hash: ''
created_at: '2026-11-29T08:47:27Z'
updated_at: '2026-12-07T02:42:19Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261129T084727Z-A
source_candidate: ''
completed_at: '2026-12-07T02:42:12Z'
closeout_note: ''
severity: P2
---

# fix: B2 references a missing testing evidence ladder PRD

workflow_kind: fix

## fix: B2 references a missing testing evidence ladder PRD

| Field | Value |
|-------|-------|
| local_id | `raw-20261129T084727Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-29T08:47:27Z |
| updated | 2026-11-29T08:47:27Z |

---

> **Freely 治理**：这是 raw issue `raw-20261129T084727Z`。实现前请用 `wt-create --raw-key 20261129T084727Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## Symptom
Three canonical B2 reference documents tell agents to consume docs/B2-docs/testing-evidence-ladder/testing-evidence-ladder-and-gate-mapping/prd.md, but that path does not exist. An agent following the B2 skill cannot open the declared evidence-ladder truth source.

## Evidence
- docs/system/workspace/skills/freely-doc-B2_IBM-execution/references/issue-materialization-checklist.md:255
- docs/system/workspace/skills/freely-doc-B2_IBM-execution/references/prd-quality-bar.md:85
- docs/system/workspace/skills/freely-doc-B2_IBM-execution/references/ibm-completion-gate.md:78
- Existing related artifacts are under docs/B2-docs/ibm/red-green/raw-20260325T033300Z/, including prd.md and issues/testing-evidence-ladder-and-gate-mapping.md.

## Expected behavior
The references resolve to the canonical existing artifact, or a stable capability document is materialized at the declared path. Add a link/path regression test so future moves cannot leave B2 guidance pointing at a missing file.

## Acceptance
- All three references resolve to an existing canonical document.
- The target preserves the five-level ladder and completion/retirement gate mapping semantics.
- A focused test checks referenced local Markdown paths exist.

### comment-20261207T024213Z
- source: system
- event: promote_finalized
- children: ["I-20261129T084727Z-A"]

拆解为以下任务:
1. [I-20261129T084727Z-A](will-be-updated)
