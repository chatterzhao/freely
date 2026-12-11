---
schema_version: '1'
local_id: raw-20261210T082727Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082727Z-A
platform_ids:
  github:
    issue_id: '5267'
    url: https://github.com/chatterzhao/freely/issues/5267
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/config/acp-binary-registry/raw-20261210T082727Z/issues/I-20261210T082727Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:27:28Z'
updated_at: '2026-12-11T07:41:31Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T082727Z-A
source_candidate: ''
completed_at: '2026-12-11T07:30:00Z'
closeout_note: ''
severity: P1
---

# fix: ensure-acp-binary 仍用错误的 registry 路径（#4154 部分回退）+ 调用方吞掉 stderr

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**registry 路径 = #4154 的部分回退；MINGW triplet = 新问题；「完全静默」的说法需更正。**

## 先例

`docs/B1-docs/raw-20261103T132614Z/issue.md:44`（GH #4154）逐字记录了同一 bug：「`bin/deploy-skills:72`、`bin/ensure-acp-binary:8`、`freely:21170` 指向不存在的 `scripts/runtime/tool-registry.toml` → 三处静默降级（…ACP 工具初始化整段跳过只留一条 warn）」，修复计划在 `:56`。`docs/B1-docs/raw-20261104T080145Z/issue.md:43` 亦有记录。

**当前状态是部分修复**：`freely:90-91` 已改为使用 `paths.sh` accessor；`ensure-acp-binary` 被漏掉。

## 现状证据（HEAD 99444fe81）

`docs/system/workspace/scripts/runtime/ensure-acp-binary:9-10`：

```bash
REGISTRY="$SCRIPT_DIR/tool-registry.toml"            # 错：SCRIPT_DIR 是 .../scripts/runtime/
REGISTRY_QUERY="$SCRIPT_DIR/tool-registry-query.py"  # 对：该文件确实在 scripts/runtime/
```

规范 accessor 已存在：`scripts/runtime/paths.sh:15` `freely_tool_registry_path` → `$root/docs/system/workspace/tools/tool-registry.toml`；`:21` `freely_tool_registry_query_path`。

## 更正：「stdout/stderr 全空」不成立

`ensure-acp-binary:57-59` **确实**会往 stderr 打 `ERROR: no acp.binary for tool '<x>' in registry`。静音是**调用方**造成的：

- `freely:21562` `_found_path="$("$ensure_script" --tool "$_tool" 2>/dev/null)" || true`
- `freely:21571` `log_warn`

应改写为「调用方丢弃 stderr 并降级为 WARN」，而不是「脚本静默失败」。

## 新问题：Windows 无 triplet（无先例）

`ensure-acp-binary:66-73` 的 `case "$(uname -s):$(uname -m)"` 只覆盖 Darwin/Linux，其余一律 `TRIPLET="unknown"`。实测 `uname -s` = `MINGW64_NT-10.0-19045`，于是 github_release 类下载 URL 变成 `...-unknown.tar.gz` → 404。即使修好 registry 路径，Windows 上仍装不上。B1/B2 全量 grep `MINGW|TRIPLET` 只命中缓存路径设计笔记，无先例。

## 修复方向

1. `REGISTRY` 改用 `freely_tool_registry_path`（`paths.sh`），与 `freely:90-91` 对齐。
2. `freely:21562` 不要 `2>/dev/null`，把 stderr 透出到 warn 里。
3. 补 MINGW/MSYS/CYGWIN triplet 分支。

> **Freely 治理**：这是 raw issue `raw-20261210T082727Z`。实现前请用 `wt-create --raw-key 20261210T082727Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
