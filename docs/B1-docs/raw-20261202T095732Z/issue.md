---
schema_version: '1'
local_id: raw-20261202T095732Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261202T095732Z-A
platform_ids:
  github:
    issue_id: '4808'
    url: https://github.com/chatterzhao/freely/issues/4808
    synced_at: ''
  gitee:
    issue_id: IKZUX6
    url: https://gitee.com/zhaoquan/freely/issues/IKZUX6
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/cross-platform-compat/raw-20261202T095732Z/issues/I-20261202T095732Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-02T09:57:33Z'
updated_at: '2026-12-04T09:09:09Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261202T095732Z-A
source_candidate: ''
completed_at: '2026-12-04T08:46:08Z'
closeout_note: ''
severity: P2
---

# feat: 增加跨平台兼容门禁，自动检查 Windows/macOS/Linux 边界差异

workflow_kind: feature



## feat: 增加跨平台兼容门禁，自动检查 Windows/macOS/Linux 边界差异



| Field | Value |

|-------|-------|

| local_id | `raw-20261202T095732Z` |

| kind | `raw` |

| phase_state | `absorbed` |

| canonical | `docs/B2-docs/gate/cross-platform-compat/raw-20261202T095732Z/issues/I-20261202T095732Z-A.md` |

| created | 2026-12-02T09:57:33Z |

| updated | 2026-12-02T09:57:33Z |



---



> **Freely 治理**：这是 raw issue `raw-20261202T095732Z`。实现前请用 `wt-create --raw-key 20261202T095732Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。



## 背景

Freely 在 Windows 自举时连续暴露一类问题：同一个实现在 Windows 红、POSIX 绿，或反过来。本轮修复涉及 PYTHONPATH 分隔符、mktemp/TMPDIR 盘符路径、bash 与 native Python 的路径边界、fcntl/msvcrt 锁、MSYS pid 存活判断、.sh 执行方式、子进程编码等。每次都是事后逐个发现，成本高且容易回归。



## 现象

- Windows 上 TMPDIR 可能是 D://Temp，mktemp -t / mktemp "\$TMPDIR/..." 产生带盘符路径，rm 被 safe-delete 拒绝。

- Windows native python 不认识 /d/... MSYS 路径；bash 也不总是接受 D://... 原生路径，跨边界必须显式转换。

- PYTHONPATH 在 Windows 用分号、POSIX 用冒号；用冒号拼接会把两个 Windows 路径合成一个。

- fcntl 仅 POSIX 有，Windows 需 msvcrt；msvcrt 无进程语义，MSYS pid 需 ps。

- subprocess 直接执行 .sh 在 Windows CreateProcess 下失败；必须 bash <posix-path>。

- 子进程输出编码在 MSYS 下可能是 GBK，需 errors=replace。



## 期望

1. 建立机器可读的跨平台兼容契约（哪些行为必须按 OS 分支，哪些是单一契约）。

2. 增加静态门禁（可嵌入 pre-commit / pr-merge / CI）扫描已知反模式：

   - mktemp -t 或 mktemp "\${TMPDIR:-/tmp}/..."；

   - PYTHONPATH 用冒号拼接且存在 cygpath/Windows 路径；

   - 未归一化就把 native path 传给 bash，或把 MSYS path 传给 native python；

   - 裸 import fcntl / os.kill(pid,0) 判 MSYS pid；

   - subprocess.run([str(script)]) 执行 .sh；

   - 子进程解码未用 errors=replace；

   - 无 OS 分支的临时文件/锁/进程存活实现。

3. 门禁在 PR/commit gate 阶段报告具体文件、行号、正确写法，而不是等全量测试在某一平台失败。

4. 保留已有行为：不因静态规则误伤合规的 OS 分支实现。
