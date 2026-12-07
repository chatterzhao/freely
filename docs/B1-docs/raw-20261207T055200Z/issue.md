---
schema_version: '1'
local_id: raw-20261207T055200Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T055200Z-A
platform_ids:
  gitee:
    issue_id: IL0ZAN
    url: https://gitee.com/zhaoquan/freely/issues/IL0ZAN
    synced_at: ''
  github:
    issue_id: '4948'
    url: https://github.com/chatterzhao/freely/issues/4948
    synced_at: '2026-12-07T06:42:58Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/issues/I-20261207T055200Z-A.md
last_synced_comment_at:
  github: '2026-12-07T06:47:08Z'
  gitee: '2026-12-07T06:47:08Z'
hash: ''
created_at: '2026-12-07T05:52:00Z'
updated_at: '2026-12-07T06:47:16Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T055200Z-A
source_candidate: docs/B1-docs/raw-20261207T055200Z/candidates.md#C-20261207T055200Z-A
completed_at: '2026-12-07T06:50:00Z'
closeout_note: ''
severity: P1
---

# fix: GitHub GraphQL 传输错误被误判为 raw 副本缺失，pr-create 假拦截

workflow_kind: fix

## fix: GitHub GraphQL 传输错误被误判为 raw 副本缺失，pr-create 假拦截

| Field | Value |
|-------|-------|
| local_id | `raw-20261207T055200Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-07T05:52:00Z |
| updated | 2026-12-07T05:52:00Z |

---

> **Freely 治理**：这是 raw issue `raw-20261207T055200Z`。实现前请用 `wt-create --raw-key 20261207T055200Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
吃狗粮推进 raw-20261204T130216Z 的 guarded PR 时，pr-create-guarded 反复在 raw replica reconciliation 被拦：
[raw-reconciliation] decision=block ok=False
[raw-reconciliation] github: missing — raw key 20261204T130216Z not found
但同一时刻直接执行等价的 gh issue list --repo chatterzhao/freely --state all --search 'raw-20261204T130216Z in:title' 能返回 #4936；错误来自间歇性 'Post https://api.github.com/graphql: net/http: TLS handshake timeout'。

## 根因
docs/system/workspace/scripts/sync/platform-adapter.py 的 GitHubHandler.search_raw_issue()：当 gh issue list 返回非零 rc（TLS 超时）时，仍返回 {'matches': []}。_retry_read() 认为非 None 即成功，不做重试；_discover_one() 把 'not found' 直接映射为 status=missing（事实级诊断）。worktree-common.sh 的 gate 包装对 missing fail-fast，不再重试，pr-create-guarded 因此硬拦截。

## 期望
1. 传输错误（rc!=0 / TLS timeout / GraphQL 5xx）必须返回 None 或带 error 的 unknown 状态，不得伪造成 'missing'。
2. _discover_one 只有在读成功且确认无匹配时才判 missing；不确定时用 degraded/unknown 并记 sync-debt。
3. 为 GitHub raw 搜索补 REST 回退（list 已有 REST 回退先例，search 没有）。

## 影响
任何 GitHub 网络抖动都会让 pr-create / pr-review / pr-merge / wt-close 的副本对账假拦截，阻碍自举流程；本轮实测重复 5+ 次。

## 证据
- 回执：/var/folders/4y/s0ffqqjx6y392zmmp6rpm5_c0000gn/T/freely-replica-assert.*（github: missing）
- 直接查询：gh issue list --repo chatterzhao/freely --state all --search 'RAW-20261204T130216Z in:title' → #4936
- 传输错误：Post https://api.github.com/graphql: net/http: TLS handshake timeout

### comment-20261207T064708Z
- source: system
- event: promote_finalized
- children: ["I-20261207T055200Z-A"]

拆解为以下任务:
1. [I-20261207T055200Z-A](will-be-updated)
