---
schema_version: '1'
local_id: raw-20261207T082750Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T082750Z-A
platform_ids:
  github:
    issue_id: '4955'
    url: https://github.com/chatterzhao/freely/issues/4955
    synced_at: ''
  gitee:
    issue_id: IL11R9
    url: https://gitee.com/zhaoquan/freely/issues/IL11R9
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/pr-merge-evidence-fail-closed/raw-20261207T082750Z/issues/I-20261207T082750Z-A.md
last_synced_comment_at:
  github: '2026-12-07T12:25:49Z'
  gitee: '2026-12-07T12:25:49Z'
hash: ''
created_at: '2026-12-07T08:27:51Z'
updated_at: '2026-12-07T12:25:56Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T082750Z-A
source_candidate: docs/B1-docs/raw-20261207T082750Z/candidates.md#C-20261207T082750Z-A
completed_at: '2026-12-07T12:30:00Z'
closeout_note: ''
severity: P1
---

# fix: pr-merge 证据门禁 fail-open 导致先合并后验证

## 问题

`pr-merge-guarded:666` 的证据携带调用写成 `_attest_test_evidence_equivalent "$_test_wt" || true`，`|| true` 吞掉了证据陈旧（evidence stale）失败。门禁只打印 `evidence stale; run: freely test-gate run...` 警告，随后照常完成 merge，导致"先合并、后跑 CI"。

## 证据

- 实际发生：raw-20261206T081327Z 的 pr-merge 输出先出现 `ERROR: sensitive paths changed; must re-run test-gate`，随后 `MERGE_EXIT=0`，PR #4874 在 CI 运行之前已关闭、develop 已 push。
- 真正阻塞发生在 `wt-close` 的 `pretests-retirement-gate`，属事后检查——`wt-close` 的 usage 声称 "passed pretests" 是前置条件，与实现不符。
- 同文件 `:678` 对 push 失败明确写着 `fail-closed; no || true`，本处 self-contradiction。
- 固定测试 `test-merge-followthrough-evidence.py` 断言了 helper 被调用与打印 stale 指引，但没有断言失败时真正阻塞 merge。

## 影响

若 CI 真失败，代码已进 develop、PR 已关闭，只能事后 revert，违背"gate 必须阻塞"的核心契约。

## 修复方向

- 去掉 `|| true` 或改为 fail-closed：证据陈旧时真正中止 merge（PR 保持打开）。
- 更新 `wt-close` usage 描述，使其与"事后检查"的实现一致。
- 补充测试：断言 evidence stale 时 pr-merge 非零退出、merge 未发生。

## 范围外

- 显式 waiver/scope-skipping 不纳入（已否决）。
- 长命令超时 / CI 编排串行化属独立 CI lane，不在本 issue 范围。

> **Freely 治理**：这是 raw issue `raw-20261207T082750Z`。实现前请用 `wt-create --raw-key 20261207T082750Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261207T122549Z
- source: system
- event: promote_finalized
- children: ["I-20261207T082750Z-A"]

拆解为以下任务:
1. [I-20261207T082750Z-A](will-be-updated)
