---
schema_version: '1'
local_id: raw-20261210T082641Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082641Z-A
platform_ids:
  gitee:
    issue_id: IL1WJB
    url: https://gitee.com/zhaoquan/freely/issues/IL1WJB
    synced_at: ''
  github:
    issue_id: '5264'
    url: https://github.com/chatterzhao/freely/issues/5264
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082641Z/issues/I-20261210T082641Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:26:41Z'
updated_at: '2026-12-12T01:15:05+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T17:25:00Z'
closeout_note: ''
severity: P1
---

# fix: init 校验先于模板落地，greenfield 项目无法 bootstrap（应支持 --auto 先 materialize 再校验）

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 硬约束：runtime 行数门禁已超预算

`bin/check-runtime-size` 在 HEAD 已是红的：`docs/system/workspace/scripts/runtime/freely` **27309 行 > 预算 27166**（`docs/system/workspace/scripts/runtime/.size-budget`）。门禁要求「extract a subcommand into bin/<cmd>; do not raise the budget」。因此任何修复若要改 `freely` 本体，必须**净减行**或把子步骤抽到 `bin/`、`scripts/runtime/*.py`；`freely_config.py` / `freely_user_env.py` 等独立文件不受此限。

## 结论（复盘后）

**valid-bug，但应改写为「init 步骤顺序不可重排」而非「校验顺序 bug」。**

## 现状证据（HEAD 99444fe81，行号复核无误）

`cmd_init` 的存在性校验在 `freely:21303-21311`，而模板复制循环在 `freely:21694-21711`（`for tmpl in "$template_dir"/*.md.template` → `$project/docs/$target_name`）。校验**先于**任何模板落地。

由于文件必须事先存在，init 随后又会跳过自己的模板：

```
[INFO] skip: <p>/docs/CONSTITUTION.md already exists (use --force to overwrite)
[INFO] skip: <p>/docs/PROJECT_INTENT.md already exists (use --force to overwrite)
[INFO] created: <p>/docs/LAWS.md from template      # 只有未被要求的 LAWS.md 真正落地
```

即 init 自带的 PROJECT_INTENT / CONSTITUTION 模板在 greenfield 场景下**永远不会被使用**。`README.md`「初始化一个项目」的示例只在仓库里已有这两份文档时成立。

## 先例

- `docs/B1-docs/raw-20260323T143500Z/candidates.md:11` —— init「缺少『目录接管 + 空仓 bootstrap + 逐项 skip/force …』这条统一语义」。
- `docs/B1-docs/raw-20261208T160811Z/issue.md`（GH #5145）—— 「新项目 bootstrap」。
- `raw-20260405T235800Z` 的 candidate「Fresh-project bootstrap and baseline scoping followthrough」（`status: promoted`）。

## 修复方向

让 init 的步骤可重排：`--auto`（或新增 `--scaffold`）在缺文件时**先**从 `templates/*.md.template` materialize `docs/PROJECT_INTENT.md` 与 `docs/CONSTITUTION.md`，**再**做校验与配置写入。注意 runtime 行数已超预算（见上），实现应外抽到 `bin/` 或 `scripts/runtime/*.py`。

## 复现

```
mkdir newproj && cd newproj && git init
freely init --project "$PWD" --intent "$PWD/docs/PROJECT_INTENT.md" --constitution "$PWD/docs/CONSTITUTION.md" --auto
# [ERROR] intent file not found
```

> **Freely 治理**：这是 raw issue `raw-20261210T082641Z`。实现前请用 `wt-create --raw-key 20261210T082641Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
