---
schema_version: '1'
local_id: raw-20261210T124043Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T124043Z-A
platform_ids:
  gitee:
    issue_id: IL1Z0K
    url: https://gitee.com/zhaoquan/freely/issues/IL1Z0K
    synced_at: ''
  github:
    issue_id: '5333'
    url: https://github.com/chatterzhao/freely/issues/5333
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T12:40:43Z'
updated_at: '2026-12-11T14:59:29+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T124043Z-A
source_candidate: ''
completed_at: '2026-12-11T07:20:00Z'
closeout_note: ''
severity: P2
---

# fix: scan flags in-progress I-issues ignoring parent RAW state

## 现象
scan（task-lifecycle-scan.py）的 I-issue 循环把所有非终态 I-issue（in_b2_ibm / done_b2_ibm / in_dev / blocked_dev / in_verification）一律标为 `2a_non_terminal`，next_action="创建 raw issue → 工位 → 修正 I-* 文档状态"，且从不解析该 I-issue 的父 RAW 状态。实例：I-20261207T072749Z-A（phase_state=in_dev, platform_state=open, promoted_from=raw-20261207T072749Z）被扫成 i_non_terminal。

## I issue 链路（依据）
- LAWS.md §204：raw 的 `absorbed` 只表示“诉求已被某个 milestone-owned I-* 承接”（absorbed_into 指向真实 I-*、promoted_children 列出承接 I-*），不代表工作已完成。
- ibm-framework.md：raw 在 promote 到 I-* 时 phase_state 变 absorbed；此后开发/验收/关闭都发生在 I-* 上；I-* 在 merge 到 develop 后由 issue-sync close 关闭。
- raw_closeout_gate.py：raw 的 promote-finalize/处理完成要求 promoted_children 并走受控 transition。
=> 结论：RAW 真正“处理结束” == 它所有 I-issue 已 close；在此之前 I-issue 处于 in_dev 等非终态是正常进行态，不是错位。

## 影响
父 RAW 仍在处理（其 I-issue 未全部 close）时，scan 却把 in_dev 等正常在研 I-issue 当成“文档错位”任务抛给 Manager，产生假任务与重复/冲突指令，甚至可能促使提前关闭在研 I-issue，破坏父 RAW 的生命周期与门禁判定。

## 根因
task-lifecycle-scan.py “── Also check I-* issues for non-terminal state” 循环：`if phase not in LINKED_TERMINAL_PHASES: append(2a_non_terminal)`。read_issues_dir 已采集 source_raw / promoted_from，但该循环未据此解析父 raw_key，未查父 RAW 的 phase_state、是否仍有在研 I-issue、是否有 active worktree、是否真正完成。

## 复现步骤
1. 存在一个父 RAW 仍在处理（其 I-issue phase_state=in_dev，平台 issue 未关）的项目。
2. 运行 python3 docs/system/workspace/scripts/runtime/task-lifecycle-scan.py --project <root> --json
3. 观察该 I-issue 出现在 items 中，subcategory=2a_non_terminal，station=i_non_terminal。

## 修复方向（待 B1 收敛）
I-issue 循环先由 I-{raw_key}-A 或 source_raw 推导父 raw_key，查父 RAW：若父 RAW 尚未真正完成（非终态 / 仍有在研 I-issue / 有 active worktree），则跳过该 I-issue 或从结果中移除（视为正常进行态）；仅当父 RAW 已真正完成（应全部 close）而 I-issue 仍非终态时，才作为数据不一致上报。

> **Freely 治理**：这是 raw issue `raw-20261210T124043Z`。实现前请用 `wt-create --raw-key 20261210T124043Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
