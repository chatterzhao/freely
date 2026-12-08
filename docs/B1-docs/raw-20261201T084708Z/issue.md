---
schema_version: '1'
local_id: raw-20261201T084708Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T084708Z-A
platform_ids:
  gitee:
    issue_id: IKZEEH
    url: https://gitee.com/zhaoquan/freely/issues/IKZEEH
    synced_at: ''
  github:
    issue_id: '4798'
    url: https://github.com/chatterzhao/freely/issues/4798
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/sync-tooling-windows/raw-20261201T084708Z/issues/I-20261201T084708Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-01T08:47:09Z'
updated_at: '2026-12-09T00:50:15+08:00'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
- I-20261201T084708Z-A
source_candidate: ''
completed_at: '2026-12-08T17:20:00Z'
closeout_note: ''
severity: P1
---

# fix: sync-tooling broken on Windows (AF_UNIX RPC + PROJECT_ROOT)

## fix: sync-tooling broken on Windows (AF_UNIX RPC + PROJECT_ROOT)

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T084708Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T08:47:09Z |
| updated | 2026-12-01T08:47:09Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T084708Z`。实现前请用 `wt-create --raw-key 20261201T084708Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

在 Windows Git Bash + 原生 CPython 3.12 上执行：

`freely sync-tooling --source-project <main> --project <worktree>`

失败，且 `freely set-tool` 同样失败：

1. 先报 `runtime/freely: line 6250: PROJECT_ROOT: unbound variable`（调用方未 export PROJECT_ROOT 时；该处 py 片段用 ${PROJECT_ROOT} 而非 source/target project）。
2. export PROJECT_ROOT 后报 `agent-table: atomic worker assign failed`；直接探测 agent_working 得到 `AttributeError: module 'socket' has no attribute 'AF_UNIX'` —— 原生 Windows CPython 不提供 socket.AF_UNIX，而 agent_working._db_rpc 只用 Unix socket（/tmp/freely-db-<hash>.sock）。

## 影响

- 新工位无法通过 sync-tooling 物化 tooling（含 .freely/tool-boundary-bootstrap.md），随后 freely-package 因 allowlist 缺该文件失败；本工位只能用 runtime/freely 自带 write_project_tool_boundary_bootstrap_file 手动补齐才完成合法 activate 验收。
- `freely set-tool`、owner-lane claim 在 Windows 上均不可用。

## 复现

Windows 10 + Git Bash + Python 3.12（MSC）：

- `bin/freely sync-tooling --source-project /d/.../freely --project /d/.../worktree` → PROJECT_ROOT unbound
- 带 PROJECT_ROOT 重试 → atomic worker assign failed；`python3 -c "import socket; print(hasattr(socket,'AF_UNIX'))"` → False

## 修复方向

- agent_working/freely-db RPC 在 Windows 走可用传输（AF_UNIX 不可用时用 TCP loopback 或 named pipe），daemon 与 client 同一开关；
- sync-tooling 调用点改用 source/target project 变量，或在函数入口 load_config 后 set -u 安全读取；
- 增加 Windows 上 sync-tooling/set-tool 的集成测试；
- 与 raw-20261130T073134Z（Windows bootstrap）关联：该 raw 的 acceptance-3/4 仅覆盖错误可见性与 seed，未覆盖 tooling 物化链路。
