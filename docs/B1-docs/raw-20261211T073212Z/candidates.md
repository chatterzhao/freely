---
candidate_id: C-20261211T073212Z-A
status: promoted
source_raw: raw-20261211T073212Z
created_at: 2026-12-11
milestone: M-20261211T073212Z-A
---

## C-20261211T073212Z-A: scan 识别远端分支认领并标记 doing

- candidate_format_version: v2
- title: 让 scan 把已有远端 fix/feature 分支的 raw key 标为 doing（非 ready）
- status: promoted
- design_verdict: 设计不完整（claim 模型缺远端分支维度），与 brainstorms.md §0 一致
- anchor_refs:
  - task-lifecycle-scan.py:544-564（仅平台 doing label 过滤）
  - task-lifecycle-scan.py:1055-1070（fresh key 无条件 ready=true）
  - 真实事故 raw-20261210T111642Z（远端 PR #320/#5305 + develop 合并 715aa50fe）
- decision_reason: 只读远端分支作为第二 claim 信号，单文件改动即可阻断重复开工；PR ownership 判定作为 follow-up 不混入本轮。
- next_action: B2 物化 I-* 与 pre-tests；dev 实现 list_remote_claimed_keys + 决策树 doing 分支 + --include-claimed。
- revisit_trigger: 若远端分支长期 stale 且需强制接管，通过 doing handoff/abandon 或 --include-claimed，不得静默清空。
- acceptance_criteria:
  - 远端存在 fix/feature/raw-<key> 分支时，scan 该项 ready=false 且 doing=true。
  - 默认扫描不把该 key 列为可领取；--include-claimed 可查看 doing 明细。
  - 无远端分支的 key 行为与基线一致。
  - 远端读取失败时 fail-open（不阻断扫描），可审计。
- promotion_gate: B1 判定为设计不完整；改动面单文件；RED 测试可锁定三项行为。
- open_questions: []（PR ownership 判定作为 follow-up，不属本轮）
- acceptance_reviews:
  - reviewer: self-b1
  - mode: self-audit
  - summary: claim 三信号（平台 label/本地 claim/远端分支）已交叉核对；Option A 单文件只读改动，与真实事故证据一致。
  - verdict: pass
- promoted_issue_id: I-20261211T073212Z-A
- promoted_issue_path: docs/B2-docs/runtime/scan/raw-20261211T073212Z/issues/I-20261211T073212Z-A.md
- milestone: M-20261211T073212Z-A
- session_refs: []
