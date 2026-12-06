---
schema_version: '1'
local_id: raw-20261129T085408Z
kind: raw
phase_state: proposed
absorbed_into: ''
platform_ids:
  github:
    issue_id: '4776'
    url: https://github.com/chatterzhao/freely/issues/4776
    synced_at: ''
  gitee:
    issue_id: IKYR6A
    url: https://gitee.com/zhaoquan/freely/issues/IKYR6A
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-29T08:54:08Z'
updated_at: '2026-12-07T00:06:59+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: ''
closeout_note: ''
severity: P2
---

# fix: expose documented test-lane and check-epics-map commands

workflow_kind: fix

## fix: expose documented test-lane and check-epics-map commands

| Field | Value |
|-------|-------|
| local_id | `raw-20261129T085408Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-29T08:54:08Z |
| updated | 2026-11-29T08:54:08Z |

---

> **Freely 治理**：这是 raw issue `raw-20261129T085408Z`。实现前请用 `wt-create --raw-key 20261129T085408Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## Symptom
Canonical B2/dev/branch skills instruct agents to run freely test-lane and freely check-epics-map, but neither command is registered by the freely CLI dispatcher. The implementations exist as bin/test-lane and bin/check-epics-map, so the documented public contract is unreachable.

## Evidence
- docs/system/workspace/skills/freely-dev-loop-execution/SKILL.md:49-51 requires freely test-lane for feature-local, premerge-integration, and post-merge-followthrough.
- docs/system/workspace/skills/freely-branch-management/SKILL.md:37 repeats the test-lane contract.
- docs/system/workspace/skills/freely-doc-B2_IBM-execution/SKILL.md:317 and references/issue-materialization-checklist.md:117 require freely check-epics-map.
- docs/system/workspace/scripts/runtime/freely dispatch has no test-lane or check-epics-map entries.
- bin/test-lane and bin/check-epics-map exist and are executable.

## Expected behavior
The canonical freely CLI exposes both documented commands with --project and pass-through arguments, or the authoritative docs are corrected to the supported entry point. Add public-command contract tests to prevent recurrence.

## Acceptance
- Both documented commands work from the repository root and from another cwd with --project.
- Existing bin script behavior and freely fleet-status behavior remain unchanged.
- Focused tests assert the public command contract.
