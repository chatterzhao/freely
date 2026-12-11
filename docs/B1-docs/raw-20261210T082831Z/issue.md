---
schema_version: '1'
local_id: raw-20261210T082831Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082831Z-A
platform_ids:
  gitee:
    issue_id: IL1WKA
    url: https://gitee.com/zhaoquan/freely/issues/IL1WKA
    synced_at: ''
  github:
    issue_id: '5271'
    url: https://github.com/chatterzhao/freely/issues/5271
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:28:32Z'
updated_at: '2026-12-11T23:36:37+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: docs/B1-docs/raw-20261210T082831Z/candidates.md#C-20261210T082831Z-A
completed_at: '2026-12-11T15:45:00Z'
closeout_note: ''
severity: P1
---

# fix: init 默认解析出 tool_adapter=direct，ACP binary 探测与下载在默认路径上不可达

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**valid-bug，但「与 usage() 矛盾」的论断不成立，机制描述需按实际调用链重写。**

## 行号更正

- `resolve_tool_adapter_*` 调用：`freely:21455-21456` ✅
- ACP SDK 预检守卫：**`freely:21579`**（初版写 21578）
- `_init_acp_tool_setup`：**`freely:21603`**（初版写 21600）

## 完整调用链（逐跳核实）

1. init 在 `freely:21353` 把 `templates/config.toml.example` 复制成 `.freely/config.toml`；
2. 该模板里 `AGENT_AI_TOOL_ADAPTER = ""`、`AGENT_AI_TOOL_ADAPTER_POLICY = ""`（`templates/config.toml.example:332,335`），而 `AI_TOOL_ADAPTER = "acp"` / `AI_TOOL_ADAPTER_POLICY = "acp"` 在 `:60,65`；
3. `project_tool_selection_truth`（`freely:5611-5645`）**只读 `AGENT_AI_TOOL_*` 变体**，读到空串；
4. `freely:5655` 的 `[[ "$current_tool" == "$tool" ]]` 即 `[[ "" == "" ]]` 为真；
5. 落到 `tool_default_adapter_for_runtime ""`（`freely:21811-21814`）返回空；
6. `resolve_tool_adapter_from_policy_for_runtime "" ""`（`freely:21910-21912`）→ **`direct`**。

于是 `freely:21579` 的 ACP SDK 预检与 `freely:21603` 的 `_init_acp_tool_setup` 都不执行，`FREELY_ACP_*_BIN` 全部留空。

## 更正：不是「与 usage() 矛盾」

`usage()`（`freely:21266`）把 `--tool-adapter` 列为**可选**参数，并未承诺默认会做 ACP 探测。真正的问题是能力不可达，而不是文档说谎。

## 先例

- `freely:21451-21453` 的注释：「init only sets up ACP binaries and project paths — not AI tool/model/mode.」
- `docs/B1-docs/raw-20261209T065642Z/issue.md` 疏漏 3 —— init 现在**确实**会 `cp` example（`freely:21353`）。
- `raw-20261209T080840Z`（GH #5192）修的是**另一个** bug：`freely:21502` 改用 `... "$registry" --list` 取代错误的 `"_list_tools" ""`；**没有**动 `[[ "$tool_adapter" == "acp" ]]` 守卫。

## 实测对比

```
# 默认
$ freely init ... --auto
（无任何 ACP 相关日志；FREELY_ACP_*_BIN 全为空）

# 显式 acp
$ freely init ... --reset --auto --tool-adapter acp
[INFO] ACP tool setup: checking 5 tool(s) from registry...
[INFO]   cline: found cline at ... → updating config.toml
[INFO]   qoder: found qodercli at ... → updating config.toml
```

## 修复方向

把 **ACP binary 探测/下载**与 **adapter 决策**解耦：binary 存在性探测不依赖最终 adapter 选择；或让默认 adapter 取 registry 的 `adapters.default`（`tool_default_adapter_for_runtime` 在 `freely:21815-21823` 已有 registry 读取逻辑，只是空 tool 时提前返回空）。

> **Freely 治理**：这是 raw issue `raw-20261210T082831Z`。实现前请用 `wt-create --raw-key 20261210T082831Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
