---
schema_version: '1'
local_id: raw-20261211T085435Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL26KU
    url: https://gitee.com/zhaoquan/freely/issues/IL26KU
    synced_at: ''
  github:
    issue_id: '5465'
    url: https://github.com/chatterzhao/freely/issues/5465
    synced_at: '2026-12-11T15:59:39Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T08:54:35Z'
updated_at: '2026-12-11T16:07:56Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T16:00:00Z'
closeout_note: evidence-backed dropped：4 个断点均被专属 issue/已合并实现覆盖，见 brainstorms.md §research
  覆盖者表
severity: P2
---

# fix: dogfood 初始化后 ACP 工位链路未走通

## 现象
在 dogfood-freely 验证 ACP 时发现三处断点：
1. freely init --tool-adapter acp 因 agent-client-protocol SDK 缺失打印 ERROR，但仍继续写 config.toml；SDK 可后装，init 不应把 SDK 缺失当致命错误又不补 tooling。
2. init 后 dogfood 无 bin/，sync-tooling --source-project freely --project dogfood 报 'agent-table: target worktree has no issue raw_key (fail-closed)'；wt-create 随后报 bin/worktree-common.sh 不存在。
3. freely feedback 在 dogfood 只创建 primary(gitee) 副本（github 为 intake 被 skip），但 wt-create 的 raw-reconciliation 要求所有 configured platforms 都有副本 → 拒绝创建工位。

## 期望
init 后目标项目可直接 wt-create；或 sync-tooling 能在无 raw-key 的主项目上补 tooling；feedback 与 wt-create 对 primary/intake 角色副本的判定一致。

## ACP 验证结论
- harness-status 三角色（manager/worker/reviewer）binary=ok、caps 齐全、require gate=pass；
- opencode 有原生 'opencode acp'，registry 已配 args=['acp']；SDK 安装后 from acp import Agent 通过；
- doing-handoff 命令可执行；
- 但 config 中自定义 FREELY_ACP_HWCLOUD_BIN 指向不存在的路径时 harness-status 仍报 ok（疑似未读取该 config key）。

> **Freely 治理**：这是 raw issue `raw-20261211T085435Z`。实现前请用 `wt-create --raw-key 20261211T085435Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
