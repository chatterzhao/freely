---
schema_version: '1'
local_id: raw-20261211T102209Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T102209Z-A
platform_ids:
  gitee:
    issue_id: IL27LV
    url: https://gitee.com/zhaoquan/freely/issues/IL27LV
    synced_at: ''
  github:
    issue_id: '5471'
    url: https://github.com/chatterzhao/freely/issues/5471
    synced_at: '2026-12-11T16:40:31Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T10:22:10Z'
updated_at: '2026-12-11T16:46:07Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: docs/B1-docs/raw-20261211T102209Z/candidates.md#C-20261211T102209Z-A
completed_at: '2026-12-11T16:45:00Z'
closeout_note: ''
severity: P2
---

# fix: 缺少 DB RPC socket 时 owner-lane/ACP 委派静默降级，doctor 指引误导

## 现象
harness-status 显示 manager/worker/reviewer 的 hwcloud ACP binary_status=ok、satisfied=true（:8787/acp/ws 可达），但 pr-review 仍回退人工审查；freely doctor 报 agent_working has no entry，建议「配置 agent-table 并放置凭据」，而 agent-table 实际已配置。

## 根因
owner_lane.py 通过 agent_working.get_all 的 DB RPC 读绑定；DB RPC socket /tmp/freely-db-*.sock 不存在（daemon 未运行）时抛 AgentWorkingError，claim 返回 rows_unreadable。ACP 委派需要该身份绑定，因此无法启动 delegated worker session。

## 影响
自主开发链路的关键前提（agent 身份 + 委派）在 daemon 未启动时不可用；对外表现为 harness-status 全绿但实际无法委派，doctor 的修复建议与真实根因不符。

## 期望
doctor / harness-status 应显式检测 DB RPC socket 与 daemon 状态，给出「先启动 daemon」的可执行指引；ACP 不可用回退路径已验证可用（人工审查 verdict=pass 完成 PR 合并）。

## 证据
raw-20261210T122017Z 与 raw-20261211T014636Z 两次 pr-review 均打印「ACP 不可用 → 回退人工审查」并成功合并；直接调 _db_rpc 报 Errno 2 No such file or directory。

## 边界
仅修诊断与指引，不改 ACP 回退行为与门禁判定。

> **Freely 治理**：这是 raw issue `raw-20261211T102209Z`。实现前请用 `wt-create --raw-key 20261211T102209Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
