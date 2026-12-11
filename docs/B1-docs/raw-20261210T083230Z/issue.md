---
schema_version: '1'
local_id: raw-20261210T083230Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T083230Z-A
platform_ids:
  github:
    issue_id: '5286'
    url: https://github.com/chatterzhao/freely/issues/5286
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/cli/init-help-flags/raw-20261210T083230Z/issues/I-20261210T083230Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:32:31Z'
updated_at: '2026-12-11T09:40:26Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T083230Z-A
source_candidate: ''
completed_at: '2026-12-11T09:00:00Z'
closeout_note: ''
severity: P2
---

# fix: init --help 漏列 --reset/--reasoning-effort/--accept-default-autonomy/--to

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 硬约束：runtime 行数门禁已超预算

`bin/check-runtime-size` 在 HEAD 已是红的：`docs/system/workspace/scripts/runtime/freely` **27309 行 > 预算 27166**（`docs/system/workspace/scripts/runtime/.size-budget`）。门禁要求「extract a subcommand into bin/<cmd>; do not raise the budget」。因此任何修复若要改 `freely` 本体，必须**净减行**或把子步骤抽到 `bin/`、`scripts/runtime/*.py`；`freely_config.py` / `freely_user_env.py` 等独立文件不受此限。

## 结论（复盘后）

**valid-bug（次要），且初版有一处事实错误。**

## 更正：`cmd_init --help` 是存在的

`freely:21260-21271` 有独立的 `--help|-h` 分支并 `return 0`。初版引用 `21262-21269` 是 heredoc 正文本身，行号无误，但需说明该 help 存在。

顺带修正一条相邻先例的现状：`docs/B1-docs/raw-20261208T153138Z/issue.md:37`（GH #5125 / Gitee IL0380）称「doctor … 且入口不支持 --help」，该 issue 已是 `platform_state: closed`。

## 确认的缺口

`cmd_init --help` 只列出 `--project` / `--intent` / `--constitution` / `--tool-adapter` / `--tool-adapter-policy` / `--auto`，**漏掉实际支持的**：

- `--reset`
- `--reasoning-effort`
- `--accept-default-autonomy`
- `--force`（仅出现在 `--force --reason` 组合行里）
- `--reason`（同上）

缺必填参数时（`freely:21303-21306`）直接调用**全局** `usage()`（70+ 行、列出全部命令）然后 `exit 1`：

```
$ freely init --auto
Usage:
  freely init [--project <abs_path>] --intent <abs_file> --constitution <abs_file> ...
  freely set-tool ...
  freely sync-tooling ...
  ... （70+ 行）
$ echo $?   # 1
```

用户只缺两个参数，却拿到整个 CLI 的命令清单，没有一句说明「缺什么」。

## 先例

`docs/B1-docs/raw-20260405T235800Z/brainstorms.md:78-86` + 其 promoted candidate「CLI help and dry-run contract followthrough after canonical audit」。

## 修复方向

- 缺参时给出 init 专属的定向报错（列出缺哪个参数）。
- `--help` 与实际参数解析保持一致。

两处都是**现有行内的文本编辑**，行数持平，符合门禁。

> **Freely 治理**：这是 raw issue `raw-20261210T083230Z`。实现前请用 `wt-create --raw-key 20261210T083230Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
