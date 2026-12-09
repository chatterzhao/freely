---
schema_version: '1'
local_id: raw-20261209T080618Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T080618Z-A
platform_ids:
  github:
    issue_id: '5189'
    url: https://github.com/chatterzhao/freely/issues/5189
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:06:19Z'
updated_at: '2026-12-09T10:10:35Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T080618Z-A
source_candidate: ''
completed_at: '2026-12-09T10:00:00Z'
closeout_note: ''
severity: P1
---

# fix: acp.args 多元素被逗号 join，需多参数的 ACP 工具无法纯配置表达

<!-- workflow_kind: fix -->

## 背景 / 问题

`acp-tool-config.toml` 契约允许用 `acp.args = [...]` 声明任意 ACP 启动参数，但当前链路对**多元素 list** 的处理是坏的：查询层用逗号 join，运行时按空白拆分，两者分隔符不一致，导致多元素被拼成一个非法参数。

## 证据

三段分隔符不一致：

1. `docs/system/workspace/scripts/runtime/tool-registry-query.py:152`
   `print(",".join(str(v) for v in value))` —— list 用逗号 join
2. `docs/system/workspace/scripts/runtime/freely:14668`
   `[[ -n "$_reg_args" ]] && read -ra _acp_args <<<"$_reg_args"` —— 按空白拆分
3. `docs/system/workspace/scripts/runtime/acp-bridge.py:882`
   `acp_args = args.acp_args.split()` —— 再按空白拆分

实测：

```
# overlay: [qoder.acp] args = ["--acp", "--dangerously-skip-permissions"]
python3 tool-registry-query.py tool-registry.toml qoder acp.args
→ --acp,--dangerously-skip-permissions      # 单个非法参数

# 现有工具都是单元素，恰好掩盖了 bug
opencode acp.args → acp
cline    acp.args → --acp
```

最终 `subprocess.Popen([acp_bin] + acp_args)` 会收到字面量 `--acp,--dangerously-skip-permissions`，ACP server 启动失败。

## 影响

需要 2 个以上 ACP 参数的工具无法纯配置接入，违反"新增 ACP 不改源码"目标。接 qoder 时被迫用 `args = ["--acp --dangerously-skip-permissions"]`（单元素内含空格）绕过——这是未文档化的隐式约定，靠 `read -ra` 与 `.split()` 恰好都按空白拆才成立。

## 期望

`acp.args` 多元素能被正确传递为多个独立参数。择一：
- 查询层对 list 改用空白/换行分隔，与 `read -ra` 和 `.split()` 一致；或
- 运行时不再用 `read -ra` + `[*]` 空格拼接的隐式协议，改为显式传数组（如 NUL 分隔或重复 `--acp-arg`）。

需同时保证现有单元素工具（opencode `["acp"]`、cline `["--acp"]`）行为不变。

## 验收

- `args = ["--acp", "--dangerously-skip-permissions"]` 最终以 2 个独立 argv 传给 ACP server
- 单元素工具行为不变（opencode / cline 不回归）
- `bin/test-all` 中 acp-tool-config 相关 AT 覆盖多元素场景

> **Freely 治理**：这是 raw issue `raw-20261209T080618Z`。实现前请用 `wt-create --raw-key 20261209T080618Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
