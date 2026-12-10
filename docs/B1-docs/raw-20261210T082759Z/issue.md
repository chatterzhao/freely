---
schema_version: '1'
local_id: raw-20261210T082759Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082759Z-A
platform_ids:
  gitee:
    issue_id: IL1WK1
    url: https://gitee.com/zhaoquan/freely/issues/IL1WK1
    synced_at: ''
  github:
    issue_id: '5269'
    url: https://github.com/chatterzhao/freely/issues/5269
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/issues/I-20261210T082759Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:28:00Z'
updated_at: '2026-12-10T14:35:48Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T082759Z-A
source_candidate: ''
completed_at: '2026-12-10T14:22:00Z'
closeout_note: ''
severity: P1
---

# fix: tool-registry-query --base-tool 缺 import Path，合法 slot 被误报为命名违规

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**valid-bug，已在 HEAD 复现。** 先例只有引入者本身：`docs/B1-docs/raw-20261209T080757Z/issue.md`（GH #5191，commit `45e26d4e2`）—— 正是引入 `--base-tool` 分支的那次提交，无人记录缺失的 import。

## 现状证据（HEAD 99444fe81）

`docs/system/workspace/scripts/runtime/tool-registry-query.py`：

- `:21-22` 只 import 了 `os` 与 `sys`；
- `:131` `_runtime_dir = str(Path(__file__).resolve().parent)` → 实测 `NameError: name 'Path' is not defined`，exit 1。

下游放大（行号已复核）：

- `freely:153` `_slot_base_tool()`（初版写 152，差 1）用 `2>/dev/null` 吞掉 stderr，拿到空串；
- `freely:120` `_validate_base_tool_from_slot` 在 `:129-131` 打印 `Slot naming convention violation: <slot>`，并在 **`:132` `exit 1`** —— 这一步让它对用户可见；
- 调用点 `freely:13651`、`23201`、`23364` 全部确认。

## 为什么这条特别有害

slot 名 `cline-account-default` 完全合规（base `cline` 在 registry 中已注册），但用户看到的是：

```
[ERROR] Slot naming convention violation: cline-account-default (caller=...)
[ERROR] Expected format: {registered_base_tool}-apikey|account-{name}
```

报错把**工具自身的 NameError** 伪装成**用户配置违规**，会引导用户反复改一个没问题的 slot 名。

## 修复方向

1. 补 `from pathlib import Path`。
2. 让 `_slot_base_tool` 区分「registry 查询失败」与「slot 不合规」两种情形，不要把工具异常降级成用户配置错误。

`tool-registry-query.py` 是独立文件，不受 runtime 行数门禁约束。

> **Freely 治理**：这是 raw issue `raw-20261210T082759Z`。实现前请用 `wt-create --raw-key 20261210T082759Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
