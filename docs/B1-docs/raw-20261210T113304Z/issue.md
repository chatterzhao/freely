---
schema_version: '1'
local_id: raw-20261210T113304Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL1YJO
    url: https://gitee.com/zhaoquan/freely/issues/IL1YJO
    synced_at: ''
  github:
    issue_id: '5308'
    url: https://github.com/chatterzhao/freely/issues/5308
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T11:33:04Z'
updated_at: '2026-12-11T15:55:42Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T15:55:00Z'
closeout_note: 'dropped: 已由 commit 9ac45c00d (raw-20261210T120250Z) 实现项目级 acp-tool-config
  覆盖解析；实测 harness-status --project 报 known=true satisfied=true，证据见 brainstorms.md
  §0。'
severity: P2
---

# fix: harness-status 忽略项目级 acp-tool-config 覆盖

## 现象

项目级 ACP 工具覆盖（`<project>/.freely/acp-tool-config.toml`）对 runtime 生效，但 `freely harness-status` 看不到该工具，把三个正常工作的角色报成 `known: false / satisfied: false / unknown adapter`。

## 复现

1. 在 `.freely/acp-tool-config.toml` 定义 `[hwdevspace]`（含 acp.binary、adapters.launch_kinds、session 等）。
2. `python3 docs/system/workspace/scripts/runtime/tool-registry-query.py docs/system/workspace/tools/tool-registry.toml hwdevspace acp.binary` → `hwdevspace-acp`（覆盖已生效）。
3. `freely harness-status --json` → manager/worker/reviewer 均 `tool=hwdevspace`、`known=false`、`missing=[resume/tools/skills]`、`warnings: unknown adapter 'hwdevspace'`。

## 证据

- `docs/system/workspace/scripts/runtime/tool-registry-query.py:70-88` 实现了四层 registry 覆盖（system < home tool-registry < home acp-tool-config < project acp-tool-config）。
- `docs/system/workspace/scripts/runtime/harness_status.py:20,36-38` 与 `harness_config.py:14` 直接 `load_toml(REGISTRY_PATH)` 读单一系统 registry，未复用覆盖逻辑。

## 影响

自定义/项目级 ACP 工具无法在 harness-status / harness 门禁中得到正确能力判定，agent 会被误导为"工具不可用"，即使 ACP 端到端已验证可用（本次 `run-acp-prompt.py --agent hwdevspace-acp` 正常返回）。

## 期望修复

让 harness_status.py 与 harness_config.py 复用 tool-registry-query.py 的 `_resolve_registry`（或抽成公共模块），使覆盖层对状态/校验一致生效。配套测试：写入临时 project overlay 后 harness-status 应报告 known=true 且 capabilities 满足角色要求。

> **Freely 治理**：这是 raw issue `raw-20261210T113304Z`。实现前请用 `wt-create --raw-key 20261210T113304Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
