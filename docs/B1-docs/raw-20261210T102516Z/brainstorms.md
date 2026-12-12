---
b1_id: B1-20261210T102516Z
phase_state: completed
source_raw: raw-20261210T102516Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1WOF
produced_candidate: ''
created_at: 2026-12-12
---

# B1_IBM: sync-tooling 自举同文件 cp — dropped（已由 raw-20261210T102417Z 修复）

## 0. 设计意图审计
- 关键词族：`sync-tooling 自举` / `同文件 cp` / `config.toml` / `agent-roles.toml` → `docs/system/workspace/scripts/runtime/lib/tooling-sync.sh`, `raw-20261210T102417Z`
- 三类分层：当前真相 = `tooling-sync.sh` 已含守卫（`git show develop:...` 行 29-32、59-61，注释 `raw-20261210T102417Z`）；历史局部 = 本 issue 初版（指向 `freely` 旧行号 6247/6272）。
- 二元决策：**dropped** —— 缺陷已在 `develop` 修复并由 PR #435 合入，覆盖者证据为 `docs/system/workspace/scripts/runtime/lib/tooling-sync.sh` 中的两个 `!=` 守卫。

### 覆盖者证据（原文）
- `docs/system/workspace/scripts/runtime/lib/tooling-sync.sh:29`「raw-20261210T102417Z: self-hosting (freely_root == dev_project_root) must not cp a file onto itself」
- `:31` `if [[ "$source_cfg" != "$target_cfg" ]]; then`
- `:59` `if [[ -f "$_roles_src" && "$_roles_src" != "$_roles_dst" ]]; then`

## 0.1 全局适配
- Q1: 重复 issue 收敛；Q2: owner 为 raw-20261210T102417Z；Q3/Q4: 无。

## Decision
dropped，证据已留双平台与本 brainstorms；不重复实现。
