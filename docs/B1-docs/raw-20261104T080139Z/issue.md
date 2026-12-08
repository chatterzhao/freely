---
schema_version: 1
local_id: raw-20261104T080139Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080139Z-A
platform_ids:
  github:
    issue_id: '4172'
    url: https://github.com/chatterzhao/freely/issues/4172
    synced_at: ''
  gitee:
    issue_id: IKSWBW
    url: https://gitee.com/zhaoquan/freely/issues/IKSWBW
    synced_at: '2026-12-08T16:48:04Z'
primary_platform: github
canonical_issue_path: null
last_synced_comment_at: {}
hash: null
created_at: '2026-11-04T08:01:39Z'
updated_at: '2026-12-08T16:48:04Z'
intake_id: null
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261104T080139Z-A
source_candidate: null
completed_at: '2026-12-08T16:50:00Z'
closeout_note: null
---


# fix: agent 角色与 skill 路由缺少 schema 与版本

## 根因
agent 角色、技能表、槽位配置分散在两份 TOML 与若干 Markdown prompt 中，没有 schema、没有版本、没有路由表；缺失或格式错误时静默降级。

## 证据
- `docs/system/workspace/agents/agent-roles.toml`（技能）与 `.freely/agent-table.toml`（槽位/pool）两份真相。
- `agent-*.md` prompt 注入的技能清单与实际 `agent-roles.toml` 不一致（历史问题）。
- 无 schema 校验：字段缺失时路由回退到默认角色，不报错。
- 无版本字段：角色定义变更无法追踪兼容性。

## 影响
- 角色能力漂移无人察觉，agent 可能拿到不该有的工具。
- 新增角色需要同时改 3 处，漏改即静默降级。
- 外部项目无法验证自己的角色配置。

## 修复方案
1. 定义 `contracts/agents/roles.schema.yaml`：角色名、允许技能、槽位、pool、优先级、版本。
2. 合并或明确边界：技能归 `agent-roles.toml`，槽位归 `agent-table.toml`，两者用同一 schema 交叉校验。
3. 生成 `agent-*.md` 的技能清单，不再手写。
4. 路由失败必须显式报错，不允许默认角色兜底。

## 验收标准
- GREEN：角色配置通过 schema 校验，缺字段即失败。
- GREEN：`agent-*.md` 的技能清单由配置生成，diff 检查一致。
- GREEN：新增一个角色只需改一处配置 + 一条 schema 记录。
- GREEN：路由失败有明确错误码与日志，不再静默降级。
