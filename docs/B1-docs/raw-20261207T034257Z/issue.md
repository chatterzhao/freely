---
schema_version: '1'
local_id: raw-20261207T034257Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T034257Z-A
platform_ids:
  github:
    issue_id: '4915'
    url: https://github.com/chatterzhao/freely/issues/4915
    synced_at: ''
  gitee:
    issue_id: IL0Y7S
    url: https://gitee.com/zhaoquan/freely/issues/IL0Y7S
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/runtime/daemon/raw-20261207T034257Z/issues/I-20261207T034257Z-A.md
last_synced_comment_at:
  github: '2026-12-07T03:56:00Z'
  gitee: '2026-12-07T03:56:00Z'
hash: ''
created_at: '2026-12-07T03:42:57Z'
updated_at: '2026-12-07T03:56:07Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T034257Z-A
source_candidate: ''
completed_at: '2026-12-07T03:55:59Z'
closeout_note: ''
severity: P2
---

# fix: daemon stop 因候选 pid 变量未初始化而 unbound 崩溃

## 现象（dogfooding 实测）

执行 `freely daemon stop --project <root>` 报错并中断：
`.../runtime/freely: line ~22257: watchdog_candidates: unbound variable`（同处还有 dispatcher_candidates、supervisor_candidates）。

## 根因
`stop_project_runtime()` 中 `local ... supervisor_candidates sp watchdog_candidates dispatcher_candidates` 三个候选变量只声明未初始化。当 `run_dir/*.pid` 不存在且 `discover_*_pids` 无输出时，赋值分支/循环体都不执行 → 变量始终未赋值；随后 `if [[ -n "$watchdog_candidates" ]]` 在 `set -u` 下触发 unbound variable 崩溃。

## 影响
daemon stop 在无 watchdog/dispatcher/supervisor 进程（最常见路径）时崩溃，stop 流程中断。

## 修复方案
最小化：把三个候选变量初始化为空串（set -u 安全），不追加新功能（runtime freely 为历史债务文件）。

## 关联
- 镜像自 GitHub #4824 / Gitee IL067Y（外部无 raw-key issue）。

> **Freely 治理**：这是 raw issue `raw-20261207T034257Z`。实现前请用 `wt-create --raw-key 20261207T034257Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261207T035600Z
- source: system
- event: promote_finalized
- children: ["I-20261207T034257Z-A"]

拆解为以下任务:
1. [I-20261207T034257Z-A](will-be-updated)
