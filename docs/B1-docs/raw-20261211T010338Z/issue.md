---
schema_version: '1'
local_id: raw-20261211T010338Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T010338Z-A
platform_ids:
  gitee:
    issue_id: IL207H
    url: https://gitee.com/zhaoquan/freely/issues/IL207H
    synced_at: '2026-12-12T17:10:00Z'
  github:
    issue_id: '5370'
    url: https://github.com/chatterzhao/freely/issues/5370
    synced_at: '2026-12-12T17:10:00Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/issues/I-20261211T010338Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T01:03:38Z'
updated_at: '2026-12-12T09:13:00Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261211T010338Z-A
source_candidate: ''
completed_at: '2026-12-12T17:20:00Z'
closeout_note: ''
severity: P1
---

# fix: guarded 生命周期命令未遵守角色配置

来源 gitee IL207H / github #5370。

## 复盘结论
- `resolve_roles()` 只读 env，config.toml 中 gitee=primary / github=intake 不生效，退化为 legacy 全平台推送（向 intake 推代码，违反设计）。
- guarded 命令入口未把 config.toml 角色导出到 env，Python 与 shell 看到不同配置。
- 本轮交付：Python 侧 `resolve_roles(project=...)` 从 config.toml 回退读取（env 优先）；shell 侧 `freely_export_platform_roles()` 并在四个 guarded 入口统一调用。
- PR gate 已由其它任务改为平台中立 pr-open-check；本轮聚焦配置桥接，不改 PR 关闭路由（另立 follow-up）。
