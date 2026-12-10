---
schema_version: '1'
local_id: raw-20261210T111822Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T111822Z-A
platform_ids:
  gitee:
    issue_id: IL1YH8
    url: https://gitee.com/zhaoquan/freely/issues/IL1YH8
    synced_at: ''
  github:
    issue_id: '5300'
    url: https://github.com/chatterzhao/freely/issues/5300
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/issues/I-20261210T111822Z-A.md
last_synced_comment_at:
  github: '2026-12-10T11:30:27Z'
  gitee: '2026-12-10T11:30:27Z'
hash: ''
created_at: '2026-12-10T11:18:22Z'
updated_at: '2026-12-10T11:56:53Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T111822Z-A
source_candidate: ''
completed_at: '2026-12-10T11:30:26Z'
closeout_note: ''
severity: P1
---

# fix: task-source-scan crashes on missing PyYAML without preflight

## 现象
在干净环境执行 `freely task-source-scan --project <root>` 时，若 PyYAML 未安装，命令直接抛出 `ModuleNotFoundError: No module named 'yaml'` 原始 traceback（实测 Python 3.11 环境），没有可操作的修复提示。

## 根因
`cmd_task_source_scan` 直接调用 `task-lifecycle-scan.py`，未复用仓库已有的 `freely check-python-deps` 预检。requirements.txt 已声明 PyYAML/a2a-sdk，但扫描入口没有在启动前校验依赖是否就绪。

## 影响
新用户按 scan 入口发现任务时被原始异常打断；与 raw-20261208T152209Z 已落地的 init/doctor 依赖预检不一致，任务发现链路成为明显短板。

## 修复方案
在 `cmd_task_source_scan` 启动扫描脚本前调用 `check_python_deps`（或等价预检）：缺失依赖时打印明确的安装命令 `python3 -m pip install -r requirements.txt` 并以非零码退出，不再泄漏 traceback。`--json` 模式下输出结构化错误，保持机器可读。

## 复现
1. 在干净 python 3.11 环境不安装 PyYAML
2. 在仓库根执行 `./bin/freely task-source-scan --project "$PWD"`
3. 观察到原始 Python traceback，而不是可执行安装提示

> **Freely 治理**：这是 raw issue `raw-20261210T111822Z`。实现前请用 `wt-create --raw-key 20261210T111822Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261210T113026Z
- source: system
- event: promote_finalized
- children: ["I-20261210T111822Z-A"]

拆解为以下任务:
1. [I-20261210T111822Z-A](will-be-updated)
