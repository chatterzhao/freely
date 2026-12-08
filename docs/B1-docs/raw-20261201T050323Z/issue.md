---
schema_version: '1'
local_id: raw-20261201T050323Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T050323Z-A
platform_ids:
  gitee:
    issue_id: IKZ9GK
    url: https://gitee.com/zhaoquan/freely/issues/IKZ9GK
    synced_at: ''
  github:
    issue_id: '5084'
    url: https://github.com/chatterzhao/freely/issues/5084
    synced_at: '2026-12-08T13:37:55Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/pretests-gate/raw-20261201T050323Z/issues/I-20261201T050323Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-01T05:03:26Z'
updated_at: '2026-12-08T13:44:21Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T050323Z-A
source_candidate: ''
completed_at: '2026-12-08T13:40:00Z'
closeout_note: ''
severity: P1
---

# fix: pretests-gate staged 模式在 Windows 误判 tasks 缺失

## fix: pretests-gate staged 模式在 Windows 误判 tasks 缺失

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T050323Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T05:03:26Z |
| updated | 2026-12-01T05:03:26Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T050323Z`。实现前请用 `wt-create --raw-key 20261201T050323Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
Windows Git Bash 工位首次提交（pre-commit 钩子以 --staged-only 运行 pretests-gate）被拒绝：

[pretests-gate] blocked completion due to pre-tests evidence failures:
  - [task_closeout_missing] ...I-*.md: bound tasks file missing or unreadable: docs\B2-docs\...\verification\tasks.md.

但同一 issue 在同一工位以非 staged 模式运行 pretests-gate 时通过，tasks.md 存在且全部 [x]。

## 根因
docs/system/workspace/scripts/quality/pretests-gate 的 derive_tasks_path 在未显式提供 tasks_path 字段时返回 str(Path(pre_tests_path).with_name("tasks.md"))。Windows 上 Path 使用反斜杠，随后 staged 模式用 git show :docs\B2-docs\...\tasks.md 读取失败（git 路径用正斜杠），被当作文件缺失。

## 影响
任何 Windows 工位的首次提交都会被误挡；只能靠 issue 中显式写 tasks_path（正斜杠）绕过，属于对 schema 字段的偶然依赖。

## 修复方案
derive_tasks_path 返回 POSIX 形式（Path(...).as_posix()），确保 staged 读取跨平台；补函数级测试覆盖 Windows 派生路径。按 freely feedback → wt-create → B1/B2 → RED→GREEN → guarded PR 解决。
