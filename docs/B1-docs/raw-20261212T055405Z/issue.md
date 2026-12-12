---
schema_version: '1'
local_id: raw-20261212T055405Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261212T055405Z-A
platform_ids:
  gitee:
    issue_id: IL2AUD
    url: https://gitee.com/zhaoquan/freely/issues/IL2AUD
    synced_at: ''
  github:
    issue_id: '5506'
    url: https://github.com/chatterzhao/freely/issues/5506
    synced_at: '2026-12-12T05:57:17Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-12T05:54:06Z'
updated_at: '2026-12-12T06:00:14Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T06:00:00Z'
closeout_note: ''
severity: P2
---

# fix: pr-review-guarded 非 pass 分支 helper 定义在调用之后致 command not found

## 现象
`freely pr-review-guarded` 在 ACP bridge 不可用时回退人工审查（manual_required），但脚本崩溃：

```
Reviewer verdict: manual_required
📋 人工审查 — ACP bridge 不可用...
.../pr-review-guarded: line 846: _write_nonpass_review_doc: command not found
```

`fail` 分支（第 878 行）同样受影响。

## 根因
`raw-20261211T141535Z` 引入 `_write_nonpass_review_doc` helper 时，把**调用放在第 846/878 行，但函数定义在第 887 行**。bash 函数必须先定义后调用，因此回退路径（manual_required/fail）执行到调用点时 helper 尚未定义，报 `command not found`。`pass` 分支不受影响（它在 helper 定义之后才执行，或不调用该 helper）。

这是当前环境的常见路径：ACP bridge 不可用 → 每次 pr-review 都回退人工审查 → 必然触发此 bug。

## 证据
```
grep -n '_write_nonpass_review_doc' docs/system/workspace/scripts/worktree/pr-review-guarded
# 846:  _write_nonpass_review_doc "manual_required" ...   ← 调用
# 878:  _write_nonpass_review_doc "fail" ...              ← 调用
# 887:_write_nonpass_review_doc() {                       ← 定义（在调用之后）
```

## 期望
1. 把 `_write_nonpass_review_doc` 函数定义移到所有调用点之前（如 Step 4 之前的 helper 区），使 manual_required/fail 分支能正常写非 pass verdict 文档。
2. 加回归测试：在 ACP 不可用的回退路径下，`pr-review-guarded` 不报 `command not found`，且 `_write_nonpass_review_doc` 能被两分支调用。
3. 不改变 `review-verdict.sh` 只接受字面 `pass` 的合并门禁语义（非 pass verdict 仍拒合并）。

## 边界
- 不改变 ACP 回退策略本身；只修 helper 定义顺序。
- 不放宽任何门禁。

> **Freely 治理**：这是 raw issue `raw-20261212T055405Z`。实现前请用 `wt-create --raw-key 20261212T055405Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
