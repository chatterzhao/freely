---
schema_version: '1'
local_id: raw-20261130T153553Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261130T153553Z-A
platform_ids:
  gitee:
    issue_id: IKZ4XQ
    url: https://gitee.com/zhaoquan/freely/issues/IKZ4XQ
    synced_at: ''
  github:
    issue_id: '5088'
    url: https://github.com/chatterzhao/freely/issues/5088
    synced_at: '2026-12-08T13:52:24Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/command-wrapper/sync-tooling-project-root/raw-20261130T153553Z/issues/I-20261130T153553Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-30T15:35:54Z'
updated_at: '2026-12-08T13:57:08Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261130T153553Z-A
source_candidate: ''
completed_at: '2026-12-08T14:00:00Z'
closeout_note: ''
severity: P1
---

# fix: sync-tooling 在 worker 工位触发 PROJECT_ROOT unbound

## fix: sync-tooling 在 worker 工位触发 PROJECT_ROOT unbound

| Field | Value |
|-------|-------|
| local_id | `raw-20261130T153553Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-30T15:35:54Z |
| updated | 2026-11-30T15:35:54Z |

---

> **Freely 治理**：这是 raw issue `raw-20261130T153553Z`。实现前请用 `wt-create --raw-key 20261130T153553Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

在 fix/raw-20261130T095609Z-utf8-text-io 工位执行 bin/freely sync-tooling --project <worktree> --source-project /d/code/my-freely/freely 时失败。

## 根因
进入 agent-table worker assign 路径后引用 PROJECT_ROOT，但该调用路径未加载 config，在 set -u 下报 runtime/freely: line 6251: PROJECT_ROOT: unbound variable。同一路径也导致 bootstrap 未物化。

## 影响
非主工位无法通过 sync-tooling 生成 .freely/tool-boundary-bootstrap.md；随后 freely-package 因 allowlist 缺该文件而中止（与 raw-20261130T150738Z 现象同源），安装态无法端到端验证。

## 修复方案
- sync-tooling 入口统一解析并导出 PROJECT_ROOT（或在 worker assign 内回落到 project 参数）。
- worker assign 路径中所有 ${PROJECT_ROOT} 插值改为 set -u 安全展开。
- 补测试：从 worktree 调用 sync-tooling，断言 bootstrap 物化且无 unbound。
