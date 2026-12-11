---
schema_version: '1'
local_id: raw-20261210T083121Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T083121Z-A
platform_ids:
  gitee:
    issue_id: IL1WM3
    url: https://gitee.com/zhaoquan/freely/issues/IL1WM3
    synced_at: ''
  github:
    issue_id: '5282'
    url: https://github.com/chatterzhao/freely/issues/5282
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:31:22Z'
updated_at: '2026-12-12T03:05:59+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T083121Z-A
source_candidate: docs/B1-docs/raw-20261210T083121Z/candidates.md#C-20261210T083121Z-A
completed_at: '2026-12-11T19:07:00Z'
closeout_note: '已物化为 I-20261210T083121Z-A 并完成产物写入修复'
severity: P2
---

# fix: freely-package 把占位文件写进源码树（应直接写进 OUTPUT），静默重建 .freely 目录

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**valid-but-misframed。** 生成占位是**刻意设计**，缺陷在于**写错了位置**。

## 设计意图（初版未提）

`bin/freely-package:196-206` 的注释写得很清楚：

> These files are produced by `freely set-tool` / `freely init` via `write_project_tool_boundary_bootstrap_file` … On a machine that never materialised tooling they are absent, which used to abort packaging … We materialise an explicit *placeholder* + WARNING for these so packaging is never blocked and never silently skipped. Real content still comes from the runtime generator, so this is NOT a second source of truth.

所以「生成占位」本身是对的。

## 真实缺陷：写入源码树而非产物

`bin/freely-package:291-292`：

```bash
_write_generated_placeholder "$src" "$ROOT_DIR" "$_wt_root"
echo "[package] WARNING: generated placeholder for missing runtime-managed file: $line"
```

`_write_generated_placeholder`（`:216-232`）对传入的 `$path` 执行 `mkdir -p` + `cat >"$path"`，而 `$src` 是 `$ROOT_DIR/$line` —— **源码树路径**。随后 `:294-295` 才把它 `cp` 到 `$OUTPUT`。

后果：

1. 打包是「读源码 → 产出安装态」的动作，却修改了自己的输入。
2. 本次实测：为测试先清空了源码仓的 `.freely/`，打包后它又出现（`.freely/tool-boundary-bootstrap.md`）。
3. 该路径被 `.gitignore` 忽略，`git status` **看不出来** —— 源码树被静默污染。若用户刻意保持 `.freely/` 不存在（干净 clone、CI 缓存），打包会破坏这个前提。
4. 占位内容里嵌了 `project_root` 与 `worktrees_root` 的**机器绝对路径**，被打进产物。

## 修复方向

把占位直接写进 `$OUTPUT/$line`，完全不触碰 `$src`。`bin/freely-package` 不受 runtime 行数门禁约束。

## 建议 severity

维持 P2。

> **Freely 治理**：这是 raw issue `raw-20261210T083121Z`。实现前请用 `wt-create --raw-key 20261210T083121Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
