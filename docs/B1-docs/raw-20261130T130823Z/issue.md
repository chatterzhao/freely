---
schema_version: '1'
local_id: raw-20261130T130823Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IKZ440
    url: https://gitee.com/zhaoquan/freely/issues/IKZ440
    synced_at: ''
  github:
    issue_id: '5076'
    url: https://github.com/chatterzhao/freely/issues/5076
    synced_at: '2026-12-08T13:25:49Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-30T13:08:32Z'
updated_at: '2026-12-08T13:30:52Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-08T13:30:00Z'
closeout_note: 已由 develop 中 pre-commit.sh:54 的 sed -E s/^[*+][[:space:]]*// 覆盖，无残留实现。''
severity: P1
---

# fix: pre-commit orphan audit misparses '+ ' worktree branches

## fix: pre-commit orphan audit misparses '+ ' worktree branches

| Field | Value |
|-------|-------|
| local_id | `raw-20261130T130823Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-30T13:08:32Z |
| updated | 2026-11-30T13:08:32Z |

---

> **Freely ÖÎÀí**£ºÕâÊÇ raw issue `raw-20261130T130823Z`¡£ʵÏÖǰÇëÓÃ `wt-create --raw-key 20261130T130823Z` ´´½¨רÊô¹¤λ£¬ȷ±£´úÂëÐ޸ÄÔڰüº¬´Ë raw-key µķÖ֧ÉϽøÐС£

## ¸ùÒò

`docs/system/workspace/hooks/pre-commit.sh` µÄ `_fleet_audit_orphans` ʹÓãº

```
git branch --list 'fix/*' ... | sed 's/^[* ]*//'
```

Git ¶ÔÒÑÓÉÆäËü worktree ¼ì³öµķÖ֧Êä³öǰ׺Ϊ `+ `£¬²»ÊÇ `* `¡£µ±ǰʵÏÖֻ°þÀë `*` ºͿո񣬱£Áô `+ `£¬ËæºóÓÃ `refs/heads/+ fix/...` ²éѯ worktree£¬±ØȻÕҲ»µ½£¬ÓÚÊǰÑËùÓв¢´æ fix/test-pre-merge ·Ö֧ÎΪ orphan£¬×è¶ÏÈκζà worktree Ìύ¡£

## ӰÏì

- ͬʱ´æÔÚÁ½¸ö fix worktree ʱ£¬ÈÎһ worktree µÄÌύ¶¼»ᱻ pre-commit ÎóÀ¹¡£
- Óû§±»ÎȥִÐÐ `wt-close --force`£¬¿ÉÄܶªʧÆäËü¹¤λµÄʵÏ֡£
- ¸ÃÎÊÌâÓëƽ̨Î޹أ¬Windows/Linux/macOS ¾ù»ᴥ·¢¡£

## ¸´ÏÖ

1. ´´½¨Á½¸ö fix worktree¡£
2. ÔÚÆäÖÐһ¸ö¹¤λִÐÐ `git commit`¡£
3. hook Êä³ö `Orphaned managed branches detected`£¬ÁгöÁíһ¸öÈÔȻ»îԾµĹ¤λ·Ö֧¡£

## Ð޸´·½°¸

ÔڽâÎö·Ö֧Áбíʱͬʱ°þÀë `+ `£¬ÀýÈç `sed -E 's/^[*+][[:space:]]*//'`£¬²¢Ôö¼ӻعé²âÊԸ²¸ǡ°µ±ǰ·Ö֧¡¢ÆäËü worktree ·Ö֧¡¢ÕæÕý orphan ·Ö֧¡±ÈýÖÖÇé¿ö¡£
