---
schema_version: '1'
local_id: raw-20261210T082712Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082712Z-A
platform_ids:
  github:
    issue_id: '5266'
    url: https://github.com/chatterzhao/freely/issues/5266
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/cli/init-ai-param/raw-20261210T082712Z/issues/I-20261210T082712Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:27:13Z'
updated_at: '2026-12-11T15:58:02Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T082712Z-A
source_candidate: ''
completed_at: '2026-12-11T10:40:00Z'
closeout_note: ''
severity: P1
---

# fix: init 推荐的 --ai 参数不存在，且 freely:13381 内部仍在调用它（自伤）

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 硬约束：runtime 行数门禁已超预算

`bin/check-runtime-size` 在 HEAD 已是红的：`docs/system/workspace/scripts/runtime/freely` **27309 行 > 预算 27166**（`docs/system/workspace/scripts/runtime/.size-budget`）。门禁要求「extract a subcommand into bin/<cmd>; do not raise the budget」。因此任何修复若要改 `freely` 本体，必须**净减行**或把子步骤抽到 `bin/`、`scripts/runtime/*.py`；`freely_config.py` / `freely_user_env.py` 等独立文件不受此限。

## 结论（复盘后）

**valid-bug，且比初版更严重：存在一条内部自伤路径。**

## 现状证据（HEAD 99444fe81）

1. **重跑硬失败**：`freely:21359-21379`，`config.toml` 已存在且未传 `--reset` 时打印提示框后 `exit 1`，没有「补齐缺失键」的幂等路径。
2. **`--ai` 不存在**：`cmd_init` 的参数解析在 `freely:21259-21284`，**没有 `--ai`**；实测 `freely init ... --reset --ai codex:auto` → `[ERROR] unknown arg: --ai`。
3. **`--ai` 仍被宣传**：`freely:21367-21368`（init 自己的提示框）、`freely:2572`（项目未初始化时的报错文案）。
4. **`parse_ai_spec()`（`freely:1322`）零调用者** —— 死代码。
5. **新增证据（初版遗漏）**：`freely:13377-13383` 内部会以 `init … --ai "…" --accept-default-autonomy` 调用 init。按当前解析器，这条路径必然死于 `unknown arg: --ai`。

## 先例

- `docs/B1-docs/raw-20260323T143500Z/brainstorms.md:272-277` 定义了 skip/force 语义。
- `docs/B1-docs/raw-20260405T235800Z` 的 candidate「Fresh-project bootstrap and baseline scoping followthrough」（`status: promoted`）。

## 死锁

`FREELY_REPO_PLATFORMS` 探测失败时形成死锁：改 config.toml 之前 init 拒绝运行，而 init 又不写平台键。

## 修复方向（净减行，契合行数门禁）

- 删除 `freely:21367-21368`、`freely:2572`、`freely:13381` 的 `--ai` 文案/调用，并删除死代码 `parse_ai_spec()`（`freely:1322`）—— **净减行**。
- 让 init 在 config.toml 已存在时走「幂等补齐」而不是硬失败。

> **Freely 治理**：这是 raw issue `raw-20261210T082712Z`。实现前请用 `wt-create --raw-key 20261210T082712Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
