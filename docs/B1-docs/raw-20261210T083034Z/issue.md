---
schema_version: '1'
local_id: raw-20261210T083034Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T083034Z-A
platform_ids:
  gitee:
    issue_id: IL1WLQ
    url: https://gitee.com/zhaoquan/freely/issues/IL1WLQ
    synced_at: ''
  github:
    issue_id: '5279'
    url: https://github.com/chatterzhao/freely/issues/5279
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:30:35Z'
updated_at: '2026-12-12T01:53:42+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T083034Z-A
source_candidate: docs/B1-docs/raw-20261210T083034Z/candidates.md#C-20261210T083034Z-A
completed_at: '2026-12-11T17:55:00Z'
closeout_note: '已物化为 I-20261210T083034Z-A 并完成实现'
severity: P2
---

# fix: init 下一步提示要求确认它已自动填好的 FREELY_REPO_PLATFORMS

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 硬约束：runtime 行数门禁已超预算

`bin/check-runtime-size` 在 HEAD 已是红的：`docs/system/workspace/scripts/runtime/freely` **27309 行 > 预算 27166**（`docs/system/workspace/scripts/runtime/.size-budget`）。门禁要求「extract a subcommand into bin/<cmd>; do not raise the budget」。因此任何修复若要改 `freely` 本体，必须**净减行**或把子步骤抽到 `bin/`、`scripts/runtime/*.py`；`freely_config.py` / `freely_user_env.py` 等独立文件不受此限。

## 结论（复盘后）

**valid-bug（次要），无先例。** 修复方式是**删行**，天然契合行数门禁。

## 现状证据（HEAD 99444fe81）

init 已在 `freely:21393-21410` 写入平台角色：

```
[INFO] detected FREELY_REPO_PLATFORMS=github,gitee from git remotes
[INFO] derived platform roles: primary=github intake=gitee from origin remote
```

config.toml 里也确实有 `FREELY_REPO_PLATFORMS` / `FREELY_PRIMARY_PLATFORM` / `FREELY_INTAKE_PLATFORMS`。

但结尾的「下一步」框（`freely:21740-21752`）仍然要求：

```
│  1. 请编辑 .freely/config.toml，检查并补充必要配置:      │
│    vim .freely/config.toml
│    至少需确认: FREELY_REPO_PLATFORMS
```

## 影响

用户被引导去做一件已经完成的事；而真正需要用户决策的事（agent-table slot、ACP adapter、凭据）在提示里既不完整也不准确 —— 见 #5275（agent-table 占位符）、#5271（默认 direct 跳过 ACP）、#5263（凭据面分叉）。

另外该框也没有指向 init 实际生成的 `.freely/config.toml.example`（`freely:21613-21618`），而 `config.toml` 的注释此时已被 upsert 抹掉（见 #5274）。

## 修复方向

「下一步」按 init 的**实际结果**生成：已自动填好的键不再列出；未完成的（slot、adapter、凭据）给出可执行命令。实现为删除/替换现有行，净减或持平。

> **Freely 治理**：这是 raw issue `raw-20261210T083034Z`。实现前请用 `wt-create --raw-key 20261210T083034Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
