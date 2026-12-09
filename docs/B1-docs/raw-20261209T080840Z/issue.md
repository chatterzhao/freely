---
schema_version: '1'
local_id: raw-20261209T080840Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T080840Z-A
platform_ids:
  gitee:
    issue_id: IL1N4A
    url: https://gitee.com/zhaoquan/freely/issues/IL1N4A
    synced_at: '2026-12-09T11:36:19Z'
  github:
    issue_id: '5192'
    url: https://github.com/chatterzhao/freely/issues/5192
    synced_at: '2026-12-09T11:36:19Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/issues/I-20261209T080840Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:08:40Z'
updated_at: '2026-12-09T19:17:19+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261209T080840Z-A
source_candidate: ''
completed_at: '2026-12-09T11:24:10Z'
closeout_note: ''
severity: P2
---

# fix: freely init 不发现 overlay 工具，自定义 ACP 永不自动填 binary 路径

<!-- workflow_kind: fix -->

## 背景 / 问题

`I-20261205T071215Z-A`（PR1）已让运行时支持 4 层 overlay，但 `freely init` 的 ACP 工具发现逻辑只扫**系统 registry 文件**，overlay 里的自定义工具永远不会被发现，`FREELY_ACP_<TOOL>_BIN` 不会被自动填入 `.freely/config.toml`。

PRD 第 33 行把 init 渲染归 PR2，属已知推迟；但当前实现还有一个**独立于 PR2 的 bug**：发现逻辑对查询脚本的调用方式本身是错的。

## 证据

`docs/system/workspace/scripts/runtime/freely:21478`：

```bash
done < <(python3 "$registry_query" "$registry" "_list_tools" "" 2>/dev/null \
  || grep '^\[[a-z]' "$registry" 2>/dev/null | sed 's/^\[//;s/\]$//' | grep -v '\.' | sort -u || true)
```

`tool-registry-query.py` 的正确列举用法是 `--list`（`main()` 中 `if len(sys.argv) == 3 and sys.argv[2] == "--list"`）。这里传的是 `argv[2]="_list_tools"`、`argv[3]=""`，会走到 `tool = "_list_tools"` → `tool not in data` → 打印 ERROR 并 `exit 1`。

因此该分支**永远失败**，恒定回退到 `grep '^\[[a-z]' "$registry"` —— 直接 grep 系统 registry 文件，overlay 完全不参与。

## 影响

- 自定义 ACP 工具不会被 `freely init` 发现，用户必须手工往 `.freely/config.toml` 写 `FREELY_ACP_<TOOL>_BIN`
- 掩盖了 overlay 支持：init 日志会显示"检查 N 个工具"，但 N 只统计系统 registry
- 与 PR1 的 4 层 overlay 契约不一致

## 期望

1. 修正调用为 `python3 "$registry_query" "$registry" --list`（或等价正确用法），让发现逻辑走组装后的 effective registry
2. 自定义工具被 init 发现后，按既有流程 `command -v <acp.binary>` 查找并 `upsert_config_key` 写入 `FREELY_ACP_<TOOL>_BIN`
3. overlay 声明了 `acp.install_method` / `acp.download_url` 时走与系统工具一致的下载/跳过分支

## 验收

- overlay 中存在 `[qoder]` 时，`freely init` 的 ACP tool setup 日志包含 qoder
- qoder 的 binary 在 PATH 中时，`FREELY_ACP_QODER_BIN` 被自动写入 `.freely/config.toml`
- 无 overlay 时 init 行为与现状完全一致
- 坏 overlay 不导致 init 崩溃

> **Freely 治理**：这是 raw issue `raw-20261209T080840Z`。实现前请用 `wt-create --raw-key 20261209T080840Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
