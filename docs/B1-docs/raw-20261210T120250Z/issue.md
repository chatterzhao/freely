---
schema_version: '1'
local_id: raw-20261210T120250Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T120250Z-A
platform_ids:
  gitee:
    issue_id: IL1YSA
    url: https://gitee.com/zhaoquan/freely/issues/IL1YSA
    synced_at: ''
  github:
    issue_id: '5322'
    url: https://github.com/chatterzhao/freely/issues/5322
    synced_at: '2026-12-10T12:18:20Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/issues/I-20261210T120250Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T12:02:51Z'
updated_at: '2026-12-10T12:21:02Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T120250Z-A
source_candidate: docs/B1-docs/raw-20261210T120250Z/candidates.md#C-20261210T120250Z-A
completed_at: '2026-12-10T12:30:00Z'
closeout_note: ''
severity: P2
---

# fix: harness-status --project ignored when resolving ACP tool overlay

## 现象
`freely harness-status --project <path> --json` 从项目外目录执行时，项目级 `.freely/acp-tool-config.toml` 中的自定义 ACP tool（如本机 hwdevspace）不生效：三个角色均报 `known=false`、`missing` 全部能力、`warnings` 含 `unknown adapter 'hwdevspace'`。同一命令在 `<path>` 目录内执行（或设置 FREELY_PROJECT=<path>）则三角色 `known=true/satisfied=true`。

## 复现
1. 项目中存在 `.freely/acp-tool-config.toml`，声明 `[hwdevspace]`（binary=hwcloud, args=[serve,--acp]）与 launch kinds。
2. `.freely/agent-table.toml` 三个角色 slot 均设为 `hwdevspace-apikey-hwdevspace`。
3. `cd /tmp && freely harness-status --project <path> --json` → 角色 unknown。
4. `cd <path> && freely harness-status --project <path> --json` 或 `FREELY_PROJECT=<path>` → 角色 satisfied。

## 根因
`tool-registry-query.py::_find_project_root()` 只用 `FREELY_PROJECT` 或当前工作目录向上寻找 `.freely/`，忽略调用方显式传入的 `--project`。`harness_status.py` / `harness_config.py` 虽接收 project 参数，但经 `_resolve_registry` 解析 overlay 时未把 project 传下去，导致校验器与实际运行时的 tool 真源不一致。

## 影响
从项目外调用 `--project` 的校验/门禁/诊断（含 CI、daemon 启动前自检）会误判自定义 ACP adapter 缺失，拒绝合法角色配置；用户只能靠 cd 或设置私有环境变量绕过。

## 期望
`--project <path>` 必须参与 overlay 解析：项目级 `<project>/.freely/acp-tool-config.toml` 在校验器中与运行时一致生效，任意 cwd 调用结果一致。补充 RED 测试覆盖：显式 project + 不同 cwd + overlay 生效。

> **Freely 治理**：这是 raw issue `raw-20261210T120250Z`。实现前请用 `wt-create --raw-key 20261210T120250Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
