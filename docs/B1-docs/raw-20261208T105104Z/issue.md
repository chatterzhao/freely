---
schema_version: '1'
local_id: raw-20261208T105104Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T105104Z-A
platform_ids:
  github:
    issue_id: '5033'
    url: https://github.com/chatterzhao/freely/issues/5033
    synced_at: ''
  gitee:
    issue_id: IL1ECA
    url: https://gitee.com/zhaoquan/freely/issues/IL1ECA
    synced_at: '2026-12-08T11:27:39Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/gitee-search-known-id/raw-20261208T105104Z/issues/I-20261208T105104Z-A.md
last_synced_comment_at:
  github: '2026-12-08T12:15:19Z'
  gitee: '2026-12-08T12:15:19Z'
hash: ''
created_at: '2026-12-08T10:51:04Z'
updated_at: '2026-12-08T12:20:46Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T105104Z-A
source_candidate: ''
completed_at: '2026-12-08T11:10:00Z'
closeout_note: ''
severity: P1
---

# fix: gitee search state=all 触发 400 阻断 wt-create

## 现象
吃狗粮执行 `freely wt-create --raw-key 20261208T095516Z --source platform --kind fix --source-platform gitee` 被拒：'raw-20261208T095516Z not found on platform or local'。但 gitee issue IL1DX3 确实存在且标题为 `[RAW-20261208T095516Z] fix: ...`。

## 根因
`platform-adapter.py` 的 GiteeHandler.search_raw_issue 硬编码 `state="all"` 传给 `gitee-issue.py search`。Gitee v5 `GET /search/issues` 不接受 `state=all`，返回 HTTP 400：`{"messages":["state does not have a valid value"]}`。search_issues 返回 None → search_raw_issue 返回 {}。GitHub GraphQL 当前不可读，于是所有平台 raw issue 都发现不了，wt-create 永远失败。

## 证据
- `gitee-issue.py search --q raw-20261208T095516Z --state all` → HTTP 400。
- 同命令 `--state open` → 正确返回 IL1DX3。
- `platform-adapter.py search raw-20261208T095516Z` → `{}`。
- curl Gitee API 用 open 状态可搜到该 issue。

## 期望
1. GiteeHandler.search_raw_issue 不再传 state=all：改为 open/closed 两次 server-side 搜索并合并（保持 fail-closed：读取失败不得伪造 absence，保留 unknown 语义）。
2. 或在 gitee-issue.py cmd_search 层把 all 规范化为 open+closed 两次请求。
3. 补契约测试：state=all 不再产生；open/closed 合并覆盖历史 closed 副本；单平台读失败按 unknown 上报而非空命中。
4. 回归：能成功 wt-create 一个 gitee 平台 raw issue。

## 研究边界（不实现）
本 issue 只记录发现。修复需在专属 fix 工位执行。

> **Freely 治理**：这是 raw issue `raw-20261208T105104Z`。实现前请用 `wt-create --raw-key 20261208T105104Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T112500Z
- source: platform-reviewer
- event: gitee_state_values

应该是不传 state 意思是全部。传接受的参数是：筛选指定状态的 issues, open(开启)、closed(完成)、rejected(拒绝)

### comment-20261208T110008Z
- source: system
- event: promote_finalized
- children: ["I-20261208T105104Z-A"]

拆解为以下任务:
1. [I-20261208T105104Z-A](will-be-updated)

### comment-20261208T121000Z
- source: system
- event: promote_finalized

拆解为以下任务:
1. [I-20261208T105104Z-A](will-be-updated)

#### resolution-20261208T121500Z
- status: discarded
- reason: 平台评审建议「不传 state 表示全部」为另一种可行实现；当前实现采用 open+closed 两次 server-side 搜索，已通过契约测试与真实 Gitee API 验证，保留三态 fail-closed 语义。该建议不推翻当前方案，故 discarded。
- resolved_by: codebuddy
