---
schema_version: '1'
local_id: raw-20261207T095011Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T095011Z-A
platform_ids:
  github:
    issue_id: '4959'
    url: https://github.com/chatterzhao/freely/issues/4959
    synced_at: ''
  gitee:
    issue_id: IL134O
    url: https://gitee.com/zhaoquan/freely/issues/IL134O
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/windows-test-lane/raw-20261207T095011Z/issues/I-20261207T095011Z-A.md
last_synced_comment_at:
  github: '2026-12-07T13:57:01Z'
  gitee: '2026-12-07T13:57:01Z'
hash: ''
created_at: '2026-12-07T09:50:13Z'
updated_at: '2026-12-08T05:48:06Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T095011Z-A
source_candidate: ''
completed_at: '2026-12-07T13:45:00Z'
closeout_note: ''
severity: P1
---

# fix: 测试裸调 bash 在 windows 命中 wsl 启动器导致失败

<!-- freely-raw-meta: {"schema_version": "1", "local_id": "raw-20261207T095011Z", "kind": "raw", "phase_state": "proposed", "absorbed_into": "", "platform_ids": {}, "primary_platform": "github", "canonical_issue_path": "", "last_synced_comment_at": {}, "hash": "", "created_at": "2026-12-07T09:50:13Z", "updated_at": "2026-12-07T09:50:13Z", "intake_id": "", "author": "platform", "channel": "github", "session_refs": [], "platform_state": "open", "promoted_children": [], "source_candidate": "", "completed_at": "", "closeout_note": "", "severity": "P1"} -->
<!-- workflow_kind: fix -->

## 现象

在 Windows 本机跑 `bin/test-all --ci` 出现 `test-wt-create-claim-exit.py` 稳定失败（3 个断言全部拿到 `'?????'` 而非中文提示），而上游 develop 的 CI 证据显示该测试是 `[ok]` / 75 ok/0 failed。

沙箱明确报告：
```
PROGRAM BLOCKED BY SECURITY POLICY — wsl.exe (C:\Program Files\WSL\wsl.exe)
This block cannot be approved or bypassed.
```

## 根因（已验证）

- 测试代码 `test-wt-create-claim-exit.py:108` 用 `subprocess.run(["bash", ...])` 裸调 bash，且**没有 import `windows_test_support`**。
- Windows 上 `bash` 会命中 `C:\Windows\System32\bash.exe` / `C:\Users\...\WindowsApps\bash.exe`——这两者都是 **WSL 启动器**（最终调 `wsl.exe`），不是 Git Bash/MSYS。本机 WSL 不可用（用户启动即闪退），所以 subprocess 返回空输出 + rc=1。
- 项目早有正确解析函数 `windows_test_support.bash()`（第 17-57 行），注释明确写 *"Resolve a real MSYS/Git Bash, never the WSL launcher in System32"*，它显式跳过 `system32`/`windowsapps` 目录。但该测试没用它。
- 实测复现：`bash -c "echo 已认领"` 从 Python subprocess 启动 → 空输出 rc=1 + wsl.exe 被阻止。

## 影响面（系统性，非单点）

grep 发现至少 13 个测试文件用裸 `"bash"` 调 subprocess，其中多个是上游刚合入的：
- `test-wt-create-claim-exit.py`、`test-manual-review-round-budget.py`、`test-pretests-gate-merge-scope.py`、`test-test-all-timings.py`、`test-concurrency-singletons.py`、`test-feedback-severity.py`、`test-issue-sync-replica-guard.py`、`test-pkill-project-escape.py`、`test-raw-title-codeblock.py`、`test-source-safe-library.py`、`test-state-family-cooldown.py`、`test-state-family-execution-network.py`、`test-state-file-protocol.py`

任何一台 WSL 不可用/被禁用的 Windows 机器，这些测试都会失败或行为异常。freely 本身用 Git Bash/MSYS，**不依赖 WSL**；这是测试代码的可移植性缺陷。

## 是否已有 raw 覆盖

`raw-20261201T054157Z` 提到 WSL，但那是 runtime 未初始化变量崩溃的 Linux 复测环境，不覆盖"测试裸调 bash 命中 WSL 启动器"。无其他 raw 覆盖。

## 修复方案

1. 所有测试里 `subprocess.run(["bash", ...])` 统一改为 `subprocess.run(wbs.bash_args(...))` 或 `wbs.bash()`，确保拿到 Git Bash/MSYS。
2. 新增 CI 回归断言：扫描 `docs/system/workspace/scripts/tests/*.py`，禁止裸 `subprocess.run(["bash"...])`（fail-closed：发现即失败，给出文件与行号）。
3. 不改产品运行时代码；不改门禁强度（只修测试可移植性 + 加防回归断言）。
4. 验收：本机 `bin/test-all --ci` 全绿（含此前失败的 test-wt-create-claim-exit.py），且新回归测试能 RED（故意放回裸 bash 时失败）→ GREEN。

## 备注

用户无需为 WSL 放开安全黑名单——freely 不需要 WSL。

> **Freely 治理**：这是 raw issue `raw-20261207T095011Z`。实现前请用 `wt-create --raw-key 20261207T095011Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261207T135647Z
- source: system
- event: promote_finalized
- children: ["I-20261207T095011Z-A"]

拆解为以下任务:
1. [I-20261207T095011Z-A](will-be-updated)
