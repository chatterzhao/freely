---
schema_version: '1'
local_id: raw-20261210T081913Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T081913Z-A
platform_ids:
  gitee:
    issue_id: IL1WDB
    url: https://gitee.com/zhaoquan/freely/issues/IL1WDB
    synced_at: ''
  github:
    issue_id: '5259'
    url: https://github.com/chatterzhao/freely/issues/5259
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:19:14Z'
updated_at: '2026-12-11T16:33:43+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T081913Z-A
source_candidate: ''
completed_at: '2026-12-11T08:50:00Z'
closeout_note: ''
severity: P0
---

# fix: 打包清单遗漏 docs/system/workspace/tools/，安装态既无 tool-registry 也无其 example

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**valid-bug，无直接先例。** 打包清单机制本身有先例（`raw-20261106T100938Z` / GH #4205「打包 allowlist 遗漏运行时必需的 workspace 顶层文件」，已 absorbed），但那次只覆盖 `docs/system/workspace/` **顶层**文件；`tools/` 是**子目录**，不在其范围，也不在 `package-runtime-file-parity.py` 的检查范围。

## 现状证据（HEAD 99444fe81）

`docs/system/workspace/package-allowlist.txt` 列出了 `agents/`、`skills/`、`hooks/`、`scripts/`、`bin/`、`.githooks/`、`templates/`、`contracts/` 与若干 `docs/system/workspace/*.md` 顶层文件，**没有 `docs/system/workspace/tools/`**。

源树里该目录有两个文件：

```
docs/system/workspace/tools/tool-registry.toml
docs/system/workspace/tools/tool-registry.toml.example
```

安装态实测（`C:/Users/<u>/.freely/versions/20261210T0738Z-nightly/docs/system/workspace/`）确实**两个都不存在**，只有 `tools.md`（文档）被打进去了。

## 影响

1. `tool-registry.toml` 是 harness 解析的真源（`scripts/runtime/paths.sh:15` `freely_tool_registry_path` 就指向它）。安装态 `freely harness-status` 直接报 `tool registry missing`，manager/worker/reviewer 全部无法解析。
2. `tool-registry.toml.example` 是 `raw-20261205T071215Z`（GH #4840）刻意新增的**用户自助接入参考模板**，其文件头明确写着「不要改 tracked registry，把自定义 `[tool]` 块写进 `.freely/acp-tool-config.toml`」。安装态没有它，用户无从参照写 overlay —— 自助接入能力在安装态等于不存在。

## 为什么两道门禁都没拦住

- `scripts/quality/package-runtime-file-parity.py` 的 `_tracked_top_level_files()` 只取**直接位于** `docs/system/workspace/` 下的 tracked 文件（docstring 明写「not directories」），`tools/tool-registry.toml` 在子目录里，永远不进候选集。
- 其 `RUNTIME_DIRS` 为 `bin`、`scripts/runtime`、`scripts/quality`、`scripts/worktree` —— 恰好不含 `tools/`。而 `scripts/runtime/paths.sh` 里那行字面路径 `docs/system/workspace/tools/tool-registry.toml` 虽然在被扫描的目录里，但检查器比对的是「顶层文件集合」，两侧集合无交集。

## 修复方向

1. `package-allowlist.txt` 增加 `docs/system/workspace/tools/`（owner 建议 `tooling-maintainer`）。
2. `package-runtime-file-parity.py` 扩展为同时校验**被字面路径引用的子目录文件**（至少覆盖 `tools/`），否则同类遗漏会再次发生。
3. 复现：`bin/freely-package --version auto --activate` 后 `ls <install>/docs/system/workspace/tools/` 应为空。

## 建议 severity

维持 P0 —— 安装态没有 registry 等于 harness 不可用。

> **Freely 治理**：这是 raw issue `raw-20261210T081913Z`。实现前请用 `wt-create --raw-key 20261210T081913Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
