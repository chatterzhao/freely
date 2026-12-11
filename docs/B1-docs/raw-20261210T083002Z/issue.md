---
schema_version: '1'
local_id: raw-20261210T083002Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T083002Z-A
platform_ids:
  github:
    issue_id: '5277'
    url: https://github.com/chatterzhao/freely/issues/5277
    synced_at: '2026-12-11T16:30:00Z'
  gitee:
    issue_id: IL1WLI
    url: https://gitee.com/zhaoquan/freely/issues/IL1WLI
    synced_at: '2026-12-11T16:30:00Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/tooling/acp-tool-config/raw-20261210T083002Z/issues/I-20261210T083002Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:30:03Z'
updated_at: '2026-12-11T16:48:27Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T083002Z-A
source_candidate: ''
completed_at: '2026-12-11T16:45:00Z'
closeout_note: ''
severity: P2
---

# fix: bin/test-all 悬空引用 test-harness-validator-overlay.py

来源：github #5277 / gitee IL1WLI。

## 复盘结论
- `test-acp-tool-config.py` 存在且已在 `bin/test-all:29,125` 正确注册；初版「引用不存在的 test-acp-tool-config.py」不成立。
- 真正悬空的是 `bin/test-all:30,126` 注册的 `test-harness-validator-overlay.py`：全仓不存在该文件（`git log --all -- <path>` 无记录）。
- 该引用来自 `f95d4e8e2`（raw-20261209T080531Z）：harness 校验器改读组装后的 effective registry，但回归测试未随实现落地。
- `test-harness-project-overlay.py` 覆盖的是显式 project 参数解析（raw-20261210T120250Z），不覆盖两种模型能力判据对齐，不能替代本测试。
- init 渲染 `acp-tool-config.toml` 属 PR2 明确延后项，不在本 issue 范围。

## 修复方向
补 `docs/system/workspace/scripts/tests/test-harness-validator-overlay.py`，恢复 `bin/test-all` CORE/CI_CORE 已注册的回归测试；不删除注册、不留悬空引用。
