---
schema_version: '1'
local_id: raw-20261210T102705Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T102705Z-A
platform_ids:
  gitee:
    issue_id: IL1Y77
    url: https://gitee.com/zhaoquan/freely/issues/IL1Y77
    synced_at: ''
  github:
    issue_id: '5296'
    url: https://github.com/chatterzhao/freely/issues/5296
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T10:27:06Z'
updated_at: '2026-12-10T18:57:59+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: docs/B1-docs/raw-20261210T102705Z/candidates.md#C-20261210T102705Z-A
completed_at: '2026-12-10T12:58:00Z'
closeout_note: ''
severity: P2
---

# feat: raw issue 创建后无法改 severity/kind，平台单 raw 无重分类路径

<!-- workflow_kind: feature -->

## 现状

`freely feedback` 只有三个子命令（`freely:25253-25402`）：`create`、`edit`、`help`。

- `edit` 只能改 `--title` / `--body`（`freely:25261-25399`），**不能改 kind 与 severity**。
- `create` 之后没有任何 `freely` 命令可以重新分类。

severity 同时存在于两处（`platform-adapter.py:3018-3030` `severity_from_replicas()`，#4231）：平台 `severity/Pn` 标签（pull 时视为权威）与 raw frontmatter 的 `severity` 字段。

## 问题

`raw-20261125T100958Z` / `raw-20261206T081327Z` 刻意让 `feedback create` **不物化本地 issue.md**（验收 4 / 非目标 / PR review 三处一致）。于是对一条「平台单 raw」：

1. `feedback edit` 改不了 severity；
2. 本地没有 `docs/B1-docs/raw-<key>/issue.md` 可供 `issue-sync update` 读取（`bin/issue-sync.d/cmd-update.sh:21` 用 `_labels "$file"` 推标签）；
3. 唯一能物化本地的入口是内部脚本 `platform-adapter.py pull <raw_key> [target] [preferred]`（`platform-adapter.py:3400-3409`），**没有任何 `freely` 命令包装它** —— `freely` 中 `platform-adapter.py pull` 零调用（grep 只命中 `git pull`）。

结论：一条 raw issue 的 severity 在创建后**没有受支持的重分类路径**。要么直接手改平台标签（与 body 内 `<!-- freely-raw-meta -->` 的 `severity` 快照脱同步），要么走「直接调内部脚本 pull → 手改 frontmatter → `issue-sync update`」的三步手工流程。

## 实测影响

本轮 dogfood 中 `raw-20261210T083136Z`（`FREELY_HOME` 两义冲突，自举态会把全局状态写进仓库根）复盘后判定应从 P2 升 P1，但**无法通过 freely 命令完成**，只能停留在 P2 或手工改平台标签。

## 修复方向

1. 给 `freely feedback` 增加 `relabel`（或 `edit --severity` / `--kind`）子命令，同时更新平台标签与 `<!-- freely-raw-meta -->` 的 `severity` / `workflow_kind`。
2. 或者给 `freely issue-sync` 增加 `pull` 动作，把 `platform-adapter.py pull` 暴露为受支持命令，使「物化 → 改 frontmatter → update」成为正式路径。
3. 补一条回归测试：创建 raw → 改 severity → 双平台标签与 meta 快照一致。

## 修复时的硬约束

`bin/check-runtime-size` 在 HEAD 已是 RED（`freely` 27309 行 > 预算 27166）。`freely` 本体改造需净减行或外抽（可放到 `bin/` 下）。

> **Freely 治理**：这是 raw issue `raw-20261210T102705Z`。实现前请用 `wt-create --raw-key 20261210T102705Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
