---
schema_version: '1'
local_id: raw-20261209T080757Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T080757Z-A
platform_ids:
  github:
    issue_id: '5191'
    url: https://github.com/chatterzhao/freely/issues/5191
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:07:58Z'
updated_at: '2026-12-09T12:13:42Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
  - I-20261209T080757Z-A
source_candidate: ''
completed_at: '2026-12-09T12:20:00Z'
closeout_note: ''
severity: P2
---

# fix: slot 命名把 base tool 限死为 [a-z]+，带连字符/数字的工具名无法接入

<!-- workflow_kind: fix -->

## 背景 / 问题

slot 目录名约定 `{base_tool}-{apikey|account}-{name}`，但 base_tool 被硬编码限制为纯小写字母 `[a-z]+`，且 slot 后缀类型被硬编码为 `apikey` / `account` 两种。自定义 ACP 工具名只要含连字符、数字或下划线就无法接入。

## 证据

`docs/system/workspace/scripts/runtime/freely:125`：

```bash
if ! echo "$_v_slot" | grep -qE '^[a-z]+-(apikey|account)-'; then
  log_error "Slot naming convention violation: $_v_slot (caller=$_v_caller)"
  exit 1
fi
```

实测：

```
qoder-account-default      PASS
qoder-cli-account-x        REJECTED
qoder2-account-x           REJECTED
my_tool-account-x          REJECTED
```

同样的硬编码分散在多处，各自独立解析 slot 名：
- `freely:137` — `_v_bt="${_v_slot%%-*}"` 取首段
- `freely:314-317` — `_resolve_tool_family` 硬编码 `*-apikey-*` / `*-account-*` 剥离
- `freely:449-453` — `_load_slot_env_vars` 同样硬编码剥离
- `freely:228-229` — `ai_cli_tool_with_auth_assemble` 同样
- `harness_config.py:35` — `re.split(r"-(?:apikey|account)-", slot, maxsplit=1)[0]`

## 影响

- 工具名含连字符（`qoder-cli`、`my-agent`）、数字（`gpt4`、`claude3`）或下划线的 ACP 工具无法纯配置接入，必须改源码或改工具名
- `%%-*` 取首段的实现与 `re.split` 的实现对含连字符名字的解析结果不一致，是潜在的解析分歧
- 违反"新增 ACP 不改源码"目标

## 期望

base_tool 解析改为以 **registry 中已注册的 tool 名（含 aliases）** 为准做最长前缀匹配，而不是靠硬编码正则 + 取首段；slot 命名校验放宽为「能被解析出已注册 base_tool」。

## 验收

- `qoder-cli-account-x` / `qoder2-account-x` / `my_tool-account-x` 在对应 tool 已注册时能通过校验并正确解析出 base_tool
- 未注册的 base_tool 仍被拒绝，且错误信息列出当前支持的 base_tools
- 现有 4 工具（claude / codex / opencode / cline）解析结果不变
- 各处解析逻辑收敛到同一实现，不再各自硬编码

> **Freely 治理**：这是 raw issue `raw-20261209T080757Z`。实现前请用 `wt-create --raw-key 20261209T080757Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
