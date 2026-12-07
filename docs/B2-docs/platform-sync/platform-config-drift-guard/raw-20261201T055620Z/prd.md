# PRD — I-20261201T055620Z-A

## Goal

避免工位平台配置漂移时 guarded_pr_update 静默只同步单平台并返回全绿。

## 实现方案

1. platform-adapter.py 新增 `detected_git_remote_platforms()`。
2. `guarded_pr_update` 顶部：detected 中未配置的平台 → 返回 success=False, stage=configured_platforms, error 指明缺失平台。
3. 新增 `tests/test-guarded-pr-platform-drift.py`（AT-001 漂移失败、AT-002 remote 识别）。

## Dev-Loop Handoff

- 改动：platform-adapter.py、新增测试脚本。
- RED：函数缺失 / 无 fail。
- GREEN：AT-001/AT-002 通过；正常双平台路径不变。
- 验收见 `verification/pre-tests.md`。
