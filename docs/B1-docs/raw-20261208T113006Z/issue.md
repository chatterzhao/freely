---
schema_version: '1'
local_id: raw-20261208T113006Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T113006Z-A
platform_ids:
  gitee:
    issue_id: IL1EJP
    url: https://gitee.com/zhaoquan/freely/issues/IL1EJP
    synced_at: ''
  github:
    issue_id: '5044'
    url: https://github.com/chatterzhao/freely/issues/5044
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/issues/I-20261208T113006Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T11:30:06Z'
updated_at: '2026-12-08T11:58:30Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T113006Z-A
source_candidate: docs/B1-docs/raw-20261208T113006Z/candidates.md#C-20261208T113006Z-A
completed_at: '2026-12-08T11:50:00Z'
closeout_note: ''
severity: P1
---

# fix: raw closeout 与 pr-create 门禁互锁造成平台关单/PR 死锁

## 现象

吃狗粮 raw-20261208T105122Z 时，`pr-create-guarded` 要求 raw absorbed 且双平台副本 closed；`promote-finalize` 的平台关单门禁 `raw_closeout_gate.assert_legal_raw_close` 要求「产物已在 develop 或存在指向 develop 的 open PR」。因此：关平台需要 PR，PR 需要关平台，死锁。

## 证据

- pr-create 输出：`raw replicas are inconsistent` / `本地 absorbed 且平台 open`。
- promote-finalize 输出：`产物既不在 develop，也无指向 develop 的 open PR`。
- 只能在 B1 终态已提交后调用底层 `platform-adapter.close_issue` 才打破循环，随后 issue-sync batch 仍重复尝试 close（已 closed 的副本）。

## 期望

1. 对已 committed 且双平台确实无 OPEN 副本的 absorbed raw，`issue-sync batch` 应跳过 close，不再走 strict gate。
2. strict gate 的 durability 判据应接受「本地已 committed + 平台无 OPEN 副本」作为合法终态，而不是强制要求 PR 或 develop 落盘。
3. 补回归测试覆盖 absorbed→PR→merge 的正常顺序，禁止通过补字段或关闭门禁绕过。

> **Freely 治理**：这是 raw issue `raw-20261208T113006Z`。实现前请用 `wt-create --raw-key 20261208T113006Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
