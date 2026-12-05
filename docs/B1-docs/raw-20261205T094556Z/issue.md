---
schema_version: '1'
local_id: raw-20261205T094556Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T094556Z-A
platform_ids:
  github:
    issue_id: '4844'
    url: https://github.com/chatterzhao/freely/issues/4844
    synced_at: ''
  gitee:
    issue_id: IL0O8Y
    url: https://gitee.com/zhaoquan/freely/issues/IL0O8Y
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/issues/I-20261205T094556Z-A.md
last_synced_comment_at:
  github: '2026-12-05T10:18:30Z'
  gitee: '2026-12-05T10:18:30Z'
hash: ''
created_at: '2026-12-05T09:45:57Z'
updated_at: '2026-12-05T10:19:23Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261205T094556Z-A
source_candidate: ''
completed_at: '2026-12-05T10:18:20Z'
closeout_note: ''
severity: P1
---

# fix: freely-package 打包残留 __pycache__（MSYS find -exec + 因环境过大失败）

workflow_kind: fix

## fix: freely-package 打包残留 __pycache__（MSYS find -exec + 因环境过大失败）

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T094556Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/issues/I-20261205T094556Z-A.md` |
| created | 2026-12-05T09:45:57Z |
| updated | 2026-12-05T10:19:23Z |

---

> **Freely 治理**：这是 raw issue `raw-20261205T094556Z`。实现前请用 `wt-create --raw-key 20261205T094556Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`bin/test-all --ci` 中 `test-obs-ops-backlog.py` 的 `package output contains no __pycache__ or *.bak.py` 在 develop `ed067448f` 上稳定失败（10 ok / 1 failed），与本轮工位改动无关。

## 复现

在 Windows Git Bash 下构造最小 fake root（`docs/__pycache__/x.pyc`、`docs/dead.bak.py`、`docs/system/workspace/package-allowlist.txt` 含 `docs/`），执行 `bin/freely-package --version ... --output ...`。产物仍含 `docs/__pycache__/x.pyc`。

手工复现删除步骤：
```
find "$out/docs" -name __pycache__ -type d -prune -exec rm -rf {} +
# find: The environment is too large for exec().
```

## 根因

`bin/freely-package` 用 `find ... -exec rm -rf {} +` 批量删除缓存。MSYS/Git Bash 在环境变量较大时 `+` 批量 exec 会失败，而命令被 `2>/dev/null || true` 吞掉；因此打包继续、卫生断言失败。`.bak.py` 的 `-delete` 分支正常。

## 修复方向

改为逐项删除 `find ... -prune -exec rm -rf {} \;`（或读取 NUL 分隔路径循环删除），保留计数与失败可见性；不得放宽 `test-obs-ops-backlog.py` 的卫生断言。补一条「大环境变量下打包无缓存残留」的回归用例。

## 验收

- develop 上 `python3 docs/system/workspace/scripts/tests/test-obs-ops-backlog.py` → 11 ok / 0 failed。
- 大环境（模拟长 PYTHONPATH）下打包产物无 `__pycache__` / `*.bak.py`。
- macOS/Linux 打包行为不回退。

### comment-20261205T101824Z
- source: system
- event: promote_finalized
- children: ["I-20261205T094556Z-A"]

拆解为以下任务:
1. [I-20261205T094556Z-A](will-be-updated)
