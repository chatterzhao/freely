---
schema_version: '1'
local_id: raw-20261209T080723Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T080723Z-A
platform_ids:
  gitee:
    issue_id: IL1N3V
    url: https://gitee.com/zhaoquan/freely/issues/IL1N3V
    synced_at: ''
  github:
    issue_id: '5190'
    url: https://github.com/chatterzhao/freely/issues/5190
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:07:24Z'
updated_at: '2026-12-09T19:48:42+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-09T12:35:00Z'
closeout_note: ''
severity: P1
---

# fix: registry 死配置 permission.mechanism / bridge_socket_suffix 运行时零读取

<!-- workflow_kind: fix -->

## 背景 / 问题

`tool-registry.toml` / `acp-tool-config.toml` 里有两类字段，注释写得像是运行时契约，但全仓库没有任何运行时代码读取它们。用户按注释配置后行为不会改变，属于 registry 对用户的误导。

## 证据

### 1. `permission.mechanism` —— 零运行时读取

registry 中 4 个工具各自声明：

```
[claude.permission]    mechanism = "session_set_mode"
[codex.permission]     mechanism = "slot_config_toml"
[opencode.permission]  mechanism = "env_var"
[cline.permission]     mechanism = "cli_flag"
```

全仓库搜索 `permission.mechanism` 只有一处命中，且是 `tool-registry-query.py:17` 的 **docstring 举例**，不是运行时逻辑。

实际行为由 binary 名硬编码决定 —— `docs/system/workspace/scripts/runtime/acp-bridge.py:584`：

```python
def _is_claude_acp(self) -> bool:
    """session/set_mode is claude-agent-acp specific. opencode/codex don't support it."""
    return "claude-agent-acp" in self.acp_bin or self.acp_bin == "claude-agent-acp"
```

后果：自定义工具即使在 overlay 里声明 `permission.mechanism = "session_set_mode"` 也不会被调用 `session/set_mode`。实测 qoder 的 ACP `session/new` 返回 5 种 mode（default / acceptEdits / auto / dontAsk / yolo）且支持 `session/set_mode`，但因 binary 名不含 `claude-agent-acp`，该机制被静默跳过，只能退回 CLI flag 绕过。

### 2. `bridge_socket_suffix` —— 零运行时读取

4 个工具都声明（claude/codex = `"acp"`，opencode = `"opencode"`，cline = `"cline"`），代码零引用。实际 socket 命名用 base_tool，见 `freely:14525-14537`：

```bash
[[ -n "$base_tool" ]] && _suffix="-${base_tool}"
echo "/tmp/freely-acp-$(_acp_bridge_short_hash "$project")${_suffix}.sock"
```

## 影响

- 用户在 overlay 里为自定义工具声明 `permission.mechanism` / `bridge_socket_suffix` 属于无效配置，浪费排查时间
- 支持 `session/set_mode` 的自定义 ACP 工具无法纯配置启用权限模式，违反"新增 ACP 不改源码"目标
- registry 注释把死字段描述成契约，误导后续维护者

## 期望

二选一（需在实现时明确记录决策）：
- **接线**：运行时改为读 registry 的 `permission.mechanism` 决定是否调用 `session/set_mode`（含自定义 mode id 映射），`bridge_socket_suffix` 参与 socket 命名；或
- **移除**：删除死字段及其注释，避免继续误导。

倾向接线 `permission.mechanism`（qoder 等工具确实需要），`bridge_socket_suffix` 因与 base_tool 命名重复可移除。

## 验收

- overlay 声明 `permission.mechanism = "session_set_mode"` 的自定义工具，bridge 在 session/new 与 session/resume 后确实发起 `session/set_mode`
- registry 中不再存在无运行时读取的字段（或字段已接线）
- 现有 4 工具行为不回归

> **Freely 治理**：这是 raw issue `raw-20261209T080723Z`。实现前请用 `wt-create --raw-key 20261209T080723Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
