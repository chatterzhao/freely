---
schema_version: '1'
local_id: raw-20261210T082846Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082846Z-A
platform_ids:
  github:
    issue_id: '5272'
    url: https://github.com/chatterzhao/freely/issues/5272
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/cli/init-db-daemon-gate/raw-20261210T082846Z/issues/I-20261210T082846Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:28:47Z'
updated_at: '2026-12-11T11:27:26Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T082846Z-A
source_candidate: ''
completed_at: '2026-12-11T10:40:00Z'
closeout_note: ''
severity: P1
---

# fix: init 在 DB daemon / A2A 起不来时仍打印 init complete 并 exit 0

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 硬约束：runtime 行数门禁已超预算

`bin/check-runtime-size` 在 HEAD 已是红的：`docs/system/workspace/scripts/runtime/freely` **27309 行 > 预算 27166**（`docs/system/workspace/scripts/runtime/.size-budget`）。门禁要求「extract a subcommand into bin/<cmd>; do not raise the budget」。因此任何修复若要改 `freely` 本体，必须**净减行**或把子步骤抽到 `bin/`、`scripts/runtime/*.py`；`freely_config.py` / `freely_user_env.py` 等独立文件不受此限。

## 结论（复盘后）

**A2A 那一半 = duplicate；DB daemon 那一半 = 新，但相邻。**

- `docs/B1-docs/raw-20261208T152209Z/issue.md`（GH #5118 / Gitee IL037O）已逐字记录：「init 把 A2A 启动失败只当 WARN，仍打印 `init complete`…A2A 起不来不应算 init complete」。
- DB daemon 生命周期有相邻先例：`raw-20261208T162158Z`（GH #5151）、`raw-20261208T162814Z`（GH #5156，`runtime/db-socket-root`）—— 后者给 `freely:21718-21733` 加了 `setsid`。**但没有任何 issue 记录「DB daemon 起不来时 init 仍报成功」。**

## 现状证据（HEAD 99444fe81）

`freely:21729-21732` 的轮询循环**没有失败分支**：

```bash
for _ in $(seq 1 50); do ... db.ping ... break; sleep 0.1; done
```

其后 `freely:21735` `ensure_a2a_server_running`、`ensure_task_mode_gate … "wait"` 都会执行，然后 `freely:21738` 无条件 `log_info "init complete"`。

实测（Windows）：

```
[INFO] starting A2A server for <p> (mode=unix)
[WARN] A2A server process (PID 1795) died during startup
[WARN] A2A server start timed out after 15s
[INFO] init complete
$ echo $?   # 0
```

`.freely/run/db-daemon.log` 里是致命错误：

```
[ERROR] daemon start failed: module 'socket' has no attribute 'AF_UNIX'
```

`.freely/freely.db` 文件会被创建但没有进程服务它，后续 `freely task-mode get` 报 `task_mode DB query failed after 3 retries`（且同样 exit 0，见 #5273）。

## 修复方向（注意不要简单改成 exit 1）

把 init 改成 `exit 1` 会打断调用方（`freely:13377-13383` 等内部路径）。建议改为 **init 后置健康断言**：打印可区分的 `[ERROR]` + 日志路径，并让退出码可被脚本区分；或把「init 完成」的定义改为「核心依赖健康」并写进契约。runtime 行数已超预算（见上），实现应外抽。

## 建议 severity

维持 P1。

> **Freely 治理**：这是 raw issue `raw-20261210T082846Z`。实现前请用 `wt-create --raw-key 20261210T082846Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
