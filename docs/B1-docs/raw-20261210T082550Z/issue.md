---
schema_version: '1'
local_id: raw-20261210T082550Z
kind: raw
phase_state: absorbed
absorbed_into: 'I-20261210T082550Z-A'
platform_ids:
  github:
    issue_id: '5261'
    url: https://github.com/chatterzhao/freely/issues/5261
    synced_at: ''
  gitee:
    issue_id: IL1WIT
    url: https://gitee.com/zhaoquan/freely/issues/IL1WIT
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:25:51Z'
updated_at: '2026-12-11T09:17:10Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T09:31:12Z'
closeout_note: ''
severity: P0
---

# fix: init 不调用 tooling sync，新项目仍缺 bin/scripts/agents（raw-20261208T160811Z 只修了一

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 硬约束：runtime 行数门禁已超预算

`bin/check-runtime-size` 在 HEAD 已是红的：`docs/system/workspace/scripts/runtime/freely` **27309 行 > 预算 27166**（`docs/system/workspace/scripts/runtime/.size-budget`）。门禁要求「extract a subcommand into bin/<cmd>; do not raise the budget」。因此任何修复若要改 `freely` 本体，必须**净减行**或把子步骤抽到 `bin/`、`scripts/runtime/*.py`；`freely_config.py` / `freely_user_env.py` 等独立文件不受此限。

## 结论（复盘后）

**valid-bug，但是既有 issue 的未完成部分。** `raw-20261208T160811Z`（GH #5145 / Gitee IL03NO，已 absorbed 为 `I-20261208T160811Z-A` / GH #5147，`phase_state: completed`）正是「新项目 bootstrap：init 未同步 bin/ 与 docs/system/workspace/scripts/」，其 PRD 写「tooling sync 增补 bin/scripts/agents 三目录，self-host 跳过」。

**能力确实落地了**：`sync_project_tooling_from_source`（`freely:6219`）在 `:6254` 循环复制 `bin`、`docs/system/workspace/scripts`、`docs/system/workspace/agents`，`:6269-6274` 额外复制 `agents/agent-roles.toml`（`raw-20261208T154228Z` / GH #5129）。

**但 `cmd_init` 从不调用它。** 全仓 `sync_project_tooling_from_source` 的调用方只有 `cmd_sync_tooling`（`freely:21798`）；`sync-tooling` CLI 又只被 worktree 路径调用（`freely:8146`、`8155`、`10768`）。`cmd_init` 里零命中。

## 即使直接接上也会失败：两个前置条件

1. **源项目必须有 `.freely/config.toml`** —— `freely:6233-6236`：
   ```bash
   [[ -f "$source_cfg" ]] || { log_warn "skip tooling sync: source config missing at ..."; return 0; }
   ```
   安装态的 freely 根目录本身没有 `.freely/config.toml`（`.freely/` 不在打包清单里），所以 `sync-tooling --source-project <install-root>` 会静默 no-op。
2. **目标路径必须含 raw_key** —— `freely:6283-6287`：
   ```bash
   _worker_raw_key="$(printf '%s' "$target_project" | grep -oE '[0-9]{8}T[0-9]{6}Z' | head -1 || true)"
   [[ -z "$_worker_raw_key" ]] || ... ; log_error "agent-table: target worktree has no issue raw_key (fail-closed): $target_project"; return 1
   ```
   这是**worktree 假设**。全新项目路径里没有时间戳，会直接 fail-closed。

## 影响（实测）

`freely init` 成功后的项目里，`$PROJECT_ROOT/bin/agent-table-query`（`freely:4544,5044,13613,13657,14516,14531,19657,19665,23189,23356`）、`${project}/docs/system/workspace/scripts/runtime/agent_working.py`（`freely:372,403`）、`owner_lane.py`（`freely:431`）、`$PROJECT_ROOT/bin/worktree-common.sh`（`worktree/wt-create:322`）全部不存在：

```
$ freely doctor --project <p>
[ERROR] unable to resolve agent identity for <p>: agent_working has no entry
[ERROR] agent-table: unable to resolve agent identity (agent_working empty) — fail-closed
```

`doctor` 的报错还把用户引向 `agent-table.toml`，但 slot 明明配好了（`harness-status` 能正常解析），真正缺的是项目内的 runtime 脚本。

## 根路径命名（本次复盘的重点）

`SELF_ROOT`（`freely:32`）在 `raw-20261114T111702Z`（GH #5221 之前的一轮）被定为「单一根路径真源」，`PROJECT_ROOT` 明确**不是全局变量**（`freely:3687` 显式 `unset`，只在 `write_supervisor_identity_truth()` 的 heredoc 文本 `:3707` 出现）。但那个判定是在**自举**前提下做的：自举时 `SELF_ROOT == 项目根`。安装态下 `SELF_ROOT` 是 freely 安装根，与被管理项目根**不是同一个东西**，于是 `$SELF_ROOT/docs` 与 `$project/docs` 变成两套根 —— `raw-20261103T132614Z/issue.md:49` 早已记录「文档/脚本根 2 套：`$SELF_ROOT/docs`（75 处）vs `$project/docs`（14 处）→ manager 用 develop 版脚本，worker worktree 用自己分支版脚本，同一控制面里跑两代实现」。

建议把根路径收敛为**两个显式概念**：**freely root**（安装/源码根）与 **project root**（被管理项目根），并让 `paths.sh` 之类 accessor 强制区分；`SELF_ROOT` 这个名字在两种模式下含义相反，应当退役。

## 修复方向

`cmd_init` 在收尾时从 **freely root** 触发一次 tooling sync 到 **project root**，并为该场景放宽/绕过两个 worktree 专属前置条件（源 config 缺失、目标路径无 raw_key）。注意 `freely` 行数已超预算（见上），实现应抽到 `bin/` 或 `scripts/runtime/*.py`。

> **Freely 治理**：这是 raw issue `raw-20261210T082550Z`。实现前请用 `wt-create --raw-key 20261210T082550Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
