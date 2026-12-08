---
local_id: raw-20261208T162158Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL06N6
    url: https://gitee.com/zhaoquan/freely/issues/IL06N6
    synced_at: ''
  github:
    issue_id: '5151'
    url: https://github.com/chatterzhao/freely/issues/5151
    synced_at: '2026-12-08T16:22:53Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/db-daemon-detach/raw-20261208T162158Z/issues/I-20261208T162158Z-A.md
last_synced_comment_at:
  github: '2026-12-08T16:23:51Z'
hash: ''
created_at: '2026-12-03T22:03:25+08:00'
updated_at: '2026-12-08T16:23:51Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# fix: freely-db 守护进程随发起命令被 SIGTERM 收掉→db_unavailable；socket 按 project 路径哈希，跨 w

## 背景（dogfooding 实测）

freely-db daemon 反复表现为「连接不稳」。实测定位：**不是 SQLite 数据层问题，是守护进程生命周期 + socket 按 project 路径哈希**。

## 现象 / 证据

- `db-daemon.log`：`12:33:21 all tables ensured / listening on /tmp/freely-db-36235fb8f7959f56.sock` → `12:34:36 received signal SIGTERM, stopping` —— **干净 SIGTERM，不是崩溃**。
- 随后 `freely daemon status` / `task_mode` 报 `error:db_unavailable`；`agent_working RPC connect failed (...sock): No such file or directory`。

## 根因

1. **生命周期耦合（主导）**：`ensure_freely_db`（`docs/system/workspace/scripts/runtime/freely` 约 8871–8906）用
   `python3 freely_db_manager.py start --project <p> --foreground </dev/null >>log 2>&1 & ; disown`
   起 daemon —— 是「前台进程 + `&` 丢后台 + disown」，**没有 `setsid`/独立会话/监督者**。所以发起它的命令/工具体一旦结束、或被 `timeout`/`pkill` 收掉，daemon 就吃 SIGTERM 死掉、socket 被 unlink → 下次 `db.ping` 失败 → `db_unavailable`。
2. **socket 按 project 绝对路径哈希**：`_socket_path = /tmp/freely-db-<sha16(abspath(project))>.sock`。根=`36235fb8…`，任一 worktree=`af848595…`（不同）。每个 worktree 各有各的 daemon/socket；用不同 `--project` 跑，即使有 daemon 在跑也「找不到 socket」→ 看着像连接不稳。

## 数据层本身是稳的

`journal_mode=WAL` + `busy_timeout=5000` + `fcntl` 单例锁 + `_existing_daemon_alive` 探活（不误删在服 socket）——这些都没问题。

## 期望

1. daemon 用 `setsid`（或等价）真正脱离发起会话；配一个监督者（崩溃/被杀后自动重启）。
2. 同项目的守护进程/客户端统一解算到同一个 socket（或 socket 锚定 root，worktree 也复用）。
3. `ensure_freely_db` 不再把 daemon 作为可被调用方进程组回收的前台子进程。

## 复现

1. `freely daemon start --project <root> --task-mode wait`
2. 发起命令结束/被 timeout 后 → `freely daemon status` 报 `db_unavailable`。

## 环境

linux/arm64；freely [dev]；branch develop。

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T162158Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T162158Z/issue.md


#### resolution-20261208T164500Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy
