---
schema_version: '1'
local_id: raw-20261210T080526Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T080526Z-A
platform_ids:
  github:
    issue_id: '5255'
    url: https://github.com/chatterzhao/freely/issues/5255
    synced_at: ''
  gitee:
    issue_id: IL1W66
    url: https://gitee.com/zhaoquan/freely/issues/IL1W66
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:05:26Z'
updated_at: '2026-12-11T16:39:10Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: docs/B1-docs/raw-20261210T080526Z/candidates.md#C-20261210T080526Z-A
completed_at: '2026-12-11T14:30:00Z'
closeout_note: ''
severity: P1
---

# fix: wt-adopt-pr ROOT_DIR 混淆 Freely 安装根与目标项目根，用户项目场景不可用

## 背景（本轮 dogfood 接手 PR 时实测）

`freely wt-adopt-pr` 的设计是"接手他人 PR → 用 wt-create 建合规工位 → 从平台 PR 分支填充 → 标准 pr-create/pr-review/pr-merge/wt-close 收口"。本轮接手 PR #5201 时该命令**无法直接使用**。

证据 1（路径少一级）：`docs/system/workspace/scripts/worktree/wt-adopt-pr:28`
```
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd -P)"
```
脚本位于 `docs/system/workspace/scripts/worktree/`，退 4 级得到 `docs/`，不是仓库/安装根。于是 line 173 的 `"$ROOT_DIR/bin/freely"` 解析成 `<root>/docs/bin/freely`（不存在），命令报 `No such file or directory`。同目录其他脚本多用 `git rev-parse --show-toplevel`（wt-create:319）或由调用方传入根，不打这个赌。

证据 2（更深：ROOT_DIR 混淆了两种根，用户项目场景必然错）：`ROOT_DIR` 在该脚本里同时承担两种语义：
- Freely 工具根（line 147-158 的 `platform-adapter.py`、`FREELY_PROJECT_ROOT`，line 173 的 `bin/freely`）——自举时是 `/root/workspace/freely`，用户项目里应是 `FREELY_HOME`（如 `/root/.freely/versions/<v>`）。
- 被开发项目根（line 176-188 的 `git -C "$ROOT_DIR" rev-parse --abbrev-ref HEAD` / `git worktree list`）——应始终是**当前 cwd 的 git 根**（用户的 App 项目）。

自举开发 Freely 时两者恰好都是 `/root/workspace/freely`，bug 被掩盖。用户用 Freely 开发自己的应用时 `FREELY_HOME ≠ 项目根`：即使只把层级修成 5 级变成工具根，line 176-188 仍会在安装目录里查/建 worktree，而不是用户项目。

对照正确模式：`docs/system/workspace/scripts/runtime/freely:32` 用 `SELF_ROOT`（脚本相对定位 = Freely 安装/源码根），`freely_config.py init-toml` 写 `FREELY_HOME=$SELF_ROOT`；`wt-create` 的 `ROOT_DIR` 则是 cwd 项目根。二者在不同命令里被明确区分。

证据 3（测试盲区）：`docs/system/workspace/scripts/tests/test-wt-adopt-pr.py` 只做静态字符串断言（help/关键字/no gate bypass），从不执行 ROOT_DIR 解析，也不建用户项目场景；因此该 bug 能通过所有现有测试。

## 期望

1. 拆分根语义：工具/安装根用 `SELF_ROOT`/`FREELY_HOME`（或由 bin/freely 显式传入），目标项目根用 cwd 的 `git rev-parse --show-toplevel`；两处分别使用，不再共用一个 ROOT_DIR。
2. 补端到端测试：在临时"用户项目"里调用 adopt，断言 worktree 建在用户项目旁、工具从 FREELY_HOME 解析；自举场景继续通过。
3. 本轮 workaround（在 /tmp 复制脚本改 ROOT_DIR 绝对值）仅用于推进，不应成为产品行为。

## 边界

不放宽任何 gate；不绕过 doing claim（需 `--take-over --reason`）；不实现，后续由 owner 走完整流程。

## 关联（复盘补充）

本 issue 是根目录表述问题的一个具体实例。全局统一方案见 `raw-20261210T102417Z`（GitHub #5292）：把根路径表述收敛为 `freely_root`（freely 自身安装/源码根）与 `dev_project_root`（被开发项目根），并要求自举（两者相等）时语义仍然正确。

已核实的同族实例：

- `bin/issue-sync:51` 的 `ROOT_DIR` 默认是 freely 自身根，`:121` 又被 `--project` 改写为被开发项目根，且 `ISSUES_DIR="$ROOT_DIR/docs/B1-docs"` —— 与本 issue 的 `wt-adopt-pr` `ROOT_DIR` 混淆是同一模式。
- `FREELY_HOME` 写（`freely:4604` / `:21385`）= `$SELF_ROOT`，读（`freely:1359` / `:8411` / `quality/install_state.py:47`）= `~/.freely` —— 见 `raw-20261210T083136Z`。
- `workspace_root_for_project()`（`freely:18915`）忽略入参恒返回 `$SELF_ROOT/docs/system/workspace`。

修复本 issue 时请与 `raw-20261210T102417Z` 一并处置，避免各自改名后再次分叉。

> **Freely 治理**：这是 raw issue `raw-20261210T080526Z`。实现前请用 `wt-create --raw-key 20261210T080526Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
