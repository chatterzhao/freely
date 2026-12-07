---
schema_version: '1'
local_id: raw-20261130T135652Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261130T135652Z-A
platform_ids:
  gitee:
    issue_id: IKZ4H2
    url: https://gitee.com/zhaoquan/freely/issues/IKZ4H2
    synced_at: ''
  github:
    issue_id: '4909'
    url: https://github.com/chatterzhao/freely/issues/4909
    synced_at: '2026-12-07T03:15:44Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/issues/I-20261130T135652Z-A.md
last_synced_comment_at:
  gitee: '2026-12-07T03:11:10Z'
hash: ''
created_at: '2026-11-30T13:56:56Z'
updated_at: '2026-12-07T03:41:46Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261130T135652Z-A
source_candidate: ''
completed_at: '2026-12-07T03:11:08Z'
closeout_note: ''
severity: P1
---

# fix: checkpoint-guard aborts with bash bad substitution

workflow_kind: fix

## fix: checkpoint-guard aborts with bash bad substitution

| Field | Value |
|-------|-------|
| local_id | `raw-20261130T135652Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-30T13:56:56Z |
| updated | 2026-11-30T13:56:56Z |

---

> **Freely ÖÎÀí**£ºÕâÊÇ raw issue `raw-20261130T135652Z`¡£ʵÏÖǰÇëÓÃ `wt-create --raw-key 20261130T135652Z` ´´½¨רÊô¹¤λ£¬ȷ±£´úÂëÐ޸ÄÔڰüº¬´Ë raw-key µķÖ֧ÉϽøÐС£

## Symptom
Any commit made in a non-primary dev worktree is blocked. pre-commit calls bin/checkpoint-guard, which fails at:
  checkpoint-guard: line 165: ${#scopes[@]:-0}: bad substitution

## Root cause
docs/system/workspace/scripts/quality/checkpoint-guard uses ${#arr[@]:-0} four times (lines 165,166,222,227). Bash rejects a default value on the array-length expansion, and under set -e the script exits non-zero, which the hook treats as a gate failure (environment unusable).

## Fix
Use ${#arr[@]} (arrays are declared with declare -a, so set -u is safe). For JSON loops use ${arr[@]+"${arr[@]}"} so an empty array does not emit an empty string element.

## Impact
Blocks every worktree commit, so no branch can progress. Discovered while bootstrapping Windows Git Bash and fixed immediately as an unblock on fix/raw-20261130T073134Z-windows-git-bash-bootstrap.

### comment-20261207T031109Z
- source: system
- event: promote_finalized
- children: ["I-20261130T135652Z-A"]

拆解为以下任务:
1. [I-20261130T135652Z-A](will-be-updated)
