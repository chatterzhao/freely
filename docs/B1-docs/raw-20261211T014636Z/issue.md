---
schema_version: '1'
local_id: raw-20261211T014636Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T014636Z-A
platform_ids:
  github:
    issue_id: '5371'
    url: https://github.com/chatterzhao/freely/issues/5371
    synced_at: ''
  gitee:
    issue_id: IL20P5
    url: https://gitee.com/zhaoquan/freely/issues/IL20P5
    synced_at: '2026-12-11T08:50:56Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/cli/test-gate/raw-20261211T014636Z/issues/I-20261211T014636Z-A.md
last_synced_comment_at:
  github: '2026-12-11T08:50:56Z'
  gitee: '2026-12-11T08:50:56Z'
hash: ''
created_at: '2026-12-11T01:46:36Z'
updated_at: '2026-12-11T09:38:08Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261211T014636Z-A
source_candidate: ''
completed_at: '2026-12-11T09:05:00Z'
closeout_note: absorbed into I-20261211T014636Z-A after B1 audit
severity: P2
---

# fix: test-gate run -- <cmd...> 用 $* 扁平化参数导致引用丢失、命令挂起

## 现象
按 CLI 帮助使用 `freely test-gate run --worktree <wt> -- bash -c 'cmd1 && cmd2'` 时，命令挂起直到 timeout，test-gate.env 不更新。改用 `--command 'cmd1 && cmd2'` 单个参数则正常。

## 根因
bin/test-gate 的 cmd_run 在 `--` 分支用 `command="\"` 把剩余位置参数按空格拼接，丢失调用方引号。传入 `bash -c 'python3 ... && bash ...'` 被拼成 `bash -c python3 ... && bash ...`，`python3` 无脚本参数转为读 stdin，导致挂起。

## 期望
`--` 后的命令应保留 argv 边界（数组或 printf %q 重建可执行字符串），或至少在多参数且无 --command 时 fail-fast 并提示改用 --command。

## 证据
- bin/test-gate cmd_run: `--` 分支 `command="\"; break`
- 实测：`-- bash -c '...'` 3 分钟无输出；`--command '...'` 11 秒内 rc=0 且写入 TEST_EXIT_CODE/EVIDENCE_SHA256。

## 边界
仅修参数拼接，不改 machine-evidence 签名契约。

> **Freely 治理**：这是 raw issue `raw-20261211T014636Z`。实现前请用 `wt-create --raw-key 20261211T014636Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261211T085051Z
- source: system
- event: promote_finalized
- children: ["I-20261211T014636Z-A"]

拆解为以下任务:
1. [I-20261211T014636Z-A](will-be-updated)
