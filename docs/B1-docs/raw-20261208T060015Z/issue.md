---
schema_version: '1'
local_id: raw-20261208T060015Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T060015Z-A
platform_ids:
  gitee:
    issue_id: IL19V6
    url: https://gitee.com/zhaoquan/freely/issues/IL19V6
    synced_at: ''
  github:
    issue_id: '5004'
    url: https://github.com/chatterzhao/freely/issues/5004
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/ci-core-red-lights/raw-20261208T060015Z/issues/I-20261208T060015Z-A.md
last_synced_comment_at:
  github: '2026-12-08T07:41:14Z'
  gitee: '2026-12-08T07:41:14Z'
hash: ''
created_at: '2026-12-08T06:00:15Z'
updated_at: '2026-12-08T07:42:22Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T060015Z-A
source_candidate: docs/B1-docs/raw-20261208T060015Z/candidates.md#C-20261208T060015Z-A
completed_at: '2026-12-08T07:40:00Z'
closeout_note: ''
severity: P1
---

# fix: develop CI_CORE 预存红灯（4 个回归测试失败）

## 现象

`bin/test-all --ci`（CI_CORE，~80 个测试）在 develop HEAD（2026-12-08 65b08ae3b 一带）有 4 个预存失败，CI 红灯。这 4 个失败均与任何单一 feature 无关，是历次合并遗留的回归。

```
SUMMARY: 74 ok, 4 failed, known-broken=631
failing: test-actionable-comment-error.py test-runtime-tdd-evidence.py test-runtime-unit test-wt-create-doing-claim.py
```

## 4 个失败的根因（分属不同子系统）

### 1. test-wt-create-doing-claim.py（doing 认领旧测试被重工打破）
- 失败点: `test_unreadable_only_platform_does_not_claim`，断言 `claim_doing` 在"唯一可读平台查不到 raw key"时不得 acquire，实际 `acquired=True registered=['github']`。
- 根因: raw-20261207T103836Z（doing-status-readonly，合并 9b489edf6 / 5dc1f8f05 "feat(claim): decouple doing status query from claim writes"）重写了 `claim_doing` / 引入 `wt_claim_decision`，这条旧测试 mock 的 `_unique_raw_issue` 不再被新实现消费，测试语义失效。

### 2. test-actionable-comment-error.py（issue-sync 模块化后测试失联依赖）
- 失败点: `promote-finalize comment pushed once on retry`，stderr = `cmd-promote-finalize.sh: line 10: _issue_file_for: command not found`。
- 根因: `cmd-promote-finalize.sh` 现在调用 `_issue_file_for`（定义于 `lib-frontmatter.sh:24`），但该测试孤立 source `cmd-promote-finalize.sh` 时未 source `lib-frontmatter.sh`，函数未定义。

### 3. test-runtime-tdd-evidence.py（unit 测试 harness 溯源断言）
- 失败点: `every test sources the harness`（t-feedback-edit-metadata-01.sh / t-gitee-update-labels-01.sh / t-runtime-unbound-locals-01.sh）；`unit runner discovers and passes every test`（failing: t-runtime-unbound-locals-01.sh）。

### 4. test-runtime-unit（runtime 单元运行器）
- 失败点: 单测发现/执行相关断言失败（与 #3 同源，unit 运行器溯源）。

## 期望

把 develop 的 CI_CORE 打回绿灯。至少：
1. 修或退役 `test-wt-create-doing-claim.py`，使其与现行 `claim_doing`/`wt_claim_decision` 语义一致（或标 not_applicable/迁移断言）。
2. 修 `test-actionable-comment-error.py` 的依赖 source（或让 `cmd-promote-finalize.sh` 不依赖未 source 的函数）。
3. 修 `test-runtime-tdd-evidence.py` / `test-runtime-unit` 的 harness 溯源。

## 验收标准

1. `bin/test-all --ci` 在 develop 上全绿（或这 4 个测试被显式退役/迁移，且 CI_CORE 不再红）。
2. 每个修复都带对应 raw 的 B1→B2→RED→dev→GREEN 证据。

> **Freely 治理**：这是 raw issue `raw-20261208T060015Z`。实现前请用 `wt-create --raw-key 20261208T060015Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T074114Z
- source: system
- event: promote_finalized
- children: ["I-20261208T060015Z-A"]

拆解为以下任务:
1. [I-20261208T060015Z-A](will-be-updated)
