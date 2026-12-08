---
schema_version: '1'
local_id: raw-20261208T052604Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T052604Z-A
platform_ids:
  gitee:
    issue_id: IL19GU
    url: https://gitee.com/zhaoquan/freely/issues/IL19GU
    synced_at: ''
  github:
    issue_id: '4999'
    url: https://github.com/chatterzhao/freely/issues/4999
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T052604Z/issues/I-20261208T052604Z-A.md
last_synced_comment_at:
  github: '2026-12-08T05:53:42Z'
  gitee: '2026-12-08T05:53:42Z'
hash: ''
created_at: '2026-12-08T05:26:04Z'
updated_at: '2026-12-08T06:04:45Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T052604Z-A
source_candidate: ''
completed_at: '2026-12-08T05:53:41Z'
closeout_note: ''
severity: P1
---

# fix: wt-claim-decision 缺退出码致 ValueError

## 现象
wt-create 的认领检查调用 `platform-adapter.py wt-claim-decision <raw_key>` 时，命中 resume / acquired / degraded 任一分支即崩溃：

  File "platform-adapter.py", line 2594
    result, code = wt_claim_decision(...)
  ValueError: too many values to unpack (expected 2)

本会话两轮 wt-create 实测均复现（#4174、#4992 工位），但 wt-create 对该 traceback 做了 fallback（记 sync-debt、不阻塞建工位），故工位仍建成，问题被掩盖。

## 根因
`wt_claim_decision(raw_key) -> tuple[dict, int]` 声明返回 (result, exit_code) 二元组，但函数体三个分支只返回单 dict：
- resume 分支（同 session 重跑，line ~1335）
- acquired 分支（成功认领，line ~1341）
- degraded 分支（降级债，line ~1342）
而调用处 `result, code = wt_claim_decision(...)` 强制 unpack 2 元组，dict 的 key 数 >2 → ValueError。

这是 raw-20261207T103836Z（doing-status 只读解耦）合入后的回归：把原 claim-doing 的返回契约改成了 stdio 二元组，但三个新增决策分支漏补退出码。

## 影响
- resume/acquired/degraded 三种正常路径下 wt-create 的认领检查都抛 traceback，退出码不可靠；
- 依赖 `wt-claim-decision` 退出码做决策的调用方（若去掉 fallback）会被误判；
- 每次触发都在 stderr 留下噪声，干扰排障。

## 期望
1) `wt_claim_decision` 三条单返回分支补齐退出码：resume→0、acquired→0、degraded→1，与函数声明与 docstring 一致。
2) 新增回归测试：对 resume/acquired/degraded 三类路径断言 `wt-claim-decision` CLI 退出码正确且 stdout 为合法 JSON decision。

## 证据
- 代码：docs/system/workspace/scripts/sync/platform-adapter.py:1310（声明 tuple[dict,int]）与 :1335/:1341/:1342（单 dict return）；:2594（unpack 2）。
- 实测：本会话 wt-create 两次均打印 ValueError traceback（resume 场景）。

> **Freely 治理**：这是 raw issue `raw-20261208T052604Z`。实现前请用 `wt-create --raw-key 20261208T052604Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T055341Z
- source: system
- event: promote_finalized
- children: ["I-20261208T052604Z-A"]

拆解为以下任务:
1. [I-20261208T052604Z-A](will-be-updated)
