---
local_id: raw-20261208T154228Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL037T
    url: https://gitee.com/zhaoquan/freely/issues/IL037T
    synced_at: ''
  github:
    issue_id: '5129'
    url: https://github.com/chatterzhao/freely/issues/5129
    synced_at: '2026-12-08T15:43:27Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/init-agent-roles/raw-20261208T154228Z/issues/I-20261208T154228Z-A.md
last_synced_comment_at:
  github: '2026-12-08T15:45:18Z'
hash: ''
created_at: '2026-12-03T15:58:14+08:00'
updated_at: '2026-12-08T15:45:18Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# fix: [其他项目] init 未把 agents/agent-roles.toml 同步进项目，A2A 报 skills empty / AgentC

**问题场景（重点）**：在 **其他项目** init 完成后启动 A2A server 时。

**现象**：`[WARN] agent-roles.toml not found at <project>/docs/system/workspace/agents/agent-roles.toml, using empty skills`；`AgentCard is not spec-compliant - REQUIRED fields missing or empty: skills`。

**根因**：init 未把 `docs/system/workspace/agents/agent-roles.toml` 同步进目标项目，A2A 只能用空 skills，AgentCard 不合规。

**期望**：init 一并将 agents/agent-roles.toml 同步到项目；或 A2A 回退到内置默认 skills，避免 AgentCard 不合规。

**环境**：linux/arm64。

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T154228Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T154228Z/issue.md


#### resolution-20261208T155500Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy
