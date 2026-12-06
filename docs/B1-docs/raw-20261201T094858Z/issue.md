---
schema_version: '1'
local_id: raw-20261201T094858Z
kind: raw
phase_state: proposed
absorbed_into: ''
platform_ids:
  github:
    issue_id: '4802'
    url: https://github.com/chatterzhao/freely/issues/4802
    synced_at: ''
  gitee:
    issue_id: IKZFMH
    url: https://gitee.com/zhaoquan/freely/issues/IKZFMH
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-01T09:48:59Z'
updated_at: '2026-12-07T00:33:20+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: ''
closeout_note: ''
severity: P1
---

# fix: wt-close reads derived worktree dir, ignores suffixed worktree

workflow_kind: fix

## fix: wt-close reads derived worktree dir, ignores suffixed worktree

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T094858Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T09:48:59Z |
| updated | 2026-12-01T09:48:59Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T094858Z`。实现前请用 `wt-create --raw-key 20261201T094858Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

工位目录带唯一性后缀（wt-create 在冲突时生成，例如 `fix-raw-20261130T073134Z-windows-git-bash-bootstrap-c57cfac2`）时，`freely wt-close <branch> --raw-key <key>` 的 raw 对账阶段读取错误路径：

- 实际工位：`<root>/fix-raw-20261130T073134Z-windows-git-bash-bootstrap-c57cfac2`（`git worktree list` 能正确解析并打印）
- 对账读取：`<root>/fix-raw-20261130T073134Z-windows-git-bash-bootstrap/docs/B1-docs/raw-<key>/issue.md`（无后缀目录）
- 结果：`[raw-reconciliation] local: missing_local` → `raw replicas are inconsistent after merge` → closeout 被阻断

## 根因

`docs/system/workspace/scripts/worktree/wt-close:529-531` 用 `freely_wt_dir_name_for_branch` 反向推导目录名赋给 `PROJECT_WORKTREE_PATH`/`ISSUES_DIR`，而实际工位路径已经由 `_resolve_worktree_path`（545 行）正确解析为 `$wt_path`，两者不一致时下游阶段（Phase 0 comment check、Phase 1 replica reconciliation、phase_state 检查）全部读到不存在的路径。

## 影响

带后缀的工位无法正常 wt-close；Phase 0/1 还会因路径不存在而静默跳过检查（潜在的 fail-open）。

## 修复方向

1. 解析成功后统一使用 `$wt_path` 作为 PROJECT_WORKTREE_PATH/ISSUES_DIR 的真源，仅在解析失败时回退推导；
2. 增加回归测试：构造 `<branch>-<8hex>` 后缀目录，断言 wt-close 从真实路径读取 raw issue。

## 现场

本 raw 由 dogfood 触发：raw-20261130T073134Z 合并到 develop（e666f7207）后首次 wt-close 即被该缺陷阻断；现场以 `PROJECT_WORKTREE_PATH=<实际路径>` 显式覆盖完成收口，未使用 --force。
