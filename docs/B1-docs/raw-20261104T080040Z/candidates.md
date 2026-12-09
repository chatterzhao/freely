---
candidate_id: C-20261104T080040Z-A
status: promoted
source_raw: raw-20261104T080040Z
created_at: 2026-11-04
milestone: M-20261104T080040Z-A
---
## C-20261104T080040Z-A: 清理废弃脚本
- candidate_format_version: v2
- title: 删除 .bak.py + stale artifact lint
- milestone: M-20261104T080040Z-A
- status: promoted
- promoted_issue_id: I-20261104T080040Z-A
- promoted_issue_path: docs/B2-docs/tooling/stale-artifact-cleanup/raw-20261104T080040Z/issues/I-20261104T080040Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IKSWAY, check_stale_artifacts.sh
- decision_reason: 死文件与 .githooks 副本造成改错与门禁双实现。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 新增 .bak/.old 或 DEPRECATED 政策变更。
- non_goals: 不批量清理 33 处 DEPRECATED 标记（仅报告，不强制期限）；不改既有 hook 语义。
- acceptance_criteria:
  - AC-1: 仓库无 .bak/.old 版本化文件。
  - AC-2: .githooks/ 无 .sh 副本。
  - AC-3: freely check-stale-artifacts 可用且测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 删除无引用文件 + 防新增 lint，DEPRECATED 先报告不阻塞。
- session_refs:
  - tool: codebuddy
  - session_id: current
