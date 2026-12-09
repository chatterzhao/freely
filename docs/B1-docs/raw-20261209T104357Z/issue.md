---
schema_version: '1'
local_id: raw-20261209T104357Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T104357Z-A
platform_ids:
  github:
    issue_id: '5210'
    url: https://github.com/chatterzhao/freely/issues/5210
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T10:43:58Z'
updated_at: '2026-12-09T11:52:59Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
  - I-20261209T104357Z-A
source_candidate: ''
completed_at: '2026-12-09T12:00:00Z'
closeout_note: ''
severity: P2
---

# fix: doing 归属按本地 claims 判定与 session 交接

## 现象
`release_doing` 无归属校验，谁调用都能摘掉别人的 `doing`；`wt-create` 被 doing 占用时，唯一导语是「当残留 release-doing」，把「别的设备/会话占用」误导成「自己的残留」，导致误抢。跨设备/会话缺少「自己 vs 别人」的判据。

## 期望（收敛后）
1. 归属信息放被开发项目的 `.freely/doing-claims/<raw>.json`（同机可见、跨设备不可见，gitignored）。
2. 本地无记录 → 是别人的：除非人类明确授权抢（`--human-authorized --reason "原话"`），否则不抢 → 跳过、去找没 doing 的 issue。
3. 本地有记录 → 记录里 session 可用 且 当前环境 session id 也可取时比较：相等=自己、不等=别人；无法判断（记录 session=none，或本环境取不到 session id）→ 默认自己（本机多 agent 暂不细纠）。
4. `get_session_id()` 降级链：`FREELY_SESSION_ID`/`CODEBUDDY_SESSION_ID`/`CLAUDE_SESSION_ID` → 稳定祖先 `(pid+starttime)` → `none`；存进 doing-claims。
5. ACP 等稳定 session id 逻辑清晰：handoff 交接必须把 session 一起交接/改写，明确谁负责；旧侧不匹配即退让。

## 边界
- 不放宽任何门禁；未经授权/无证据一律不抢。
- 只按「本地记录 + session」判归属；device 字段仅作信息。

## 验收
- 本地无记录且未授权 → 阻塞并引导找非 doing。
- 本地有记录且 session 相等 → 正常 resume；session 不等且能判定 → 判别人（需授权）。
- 无法判定 → 默认自己。
- handoff 改绑 session，接收方读到 = 自己。

> **Freely 治理**：这是 raw issue `raw-20261209T104357Z`。实现前请用 `wt-create --raw-key 20261209T104357Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
