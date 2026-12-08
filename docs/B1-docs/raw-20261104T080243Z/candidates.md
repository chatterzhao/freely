---
candidate_id: C-20261104T080243Z-A
status: promoted
source_raw: raw-20261104T080243Z
created_at: 2026-11-04
milestone: M-20261104T080243Z-A
---
## C-20261104T080243Z-A: 命令用法统一
- candidate_format_version: v2
- title: 清理 6 处矛盾 + usage checker
- milestone: M-20261104T080243Z-A
- status: promoted
- promoted_issue_id: I-20261104T080243Z-A
- promoted_issue_path: docs/B2-docs/tooling/command-usage/raw-20261104T080243Z/issues/I-20261104T080243Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IKSWCG, usage_check.py, command_manifest.py
- decision_reason: 7 个投影面互相矛盾且无自动检测。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 命令签名变更。
- non_goals: 不一次性把 7 面全部改为生成（保留后续迭代）；不改命令实现。
- acceptance_criteria:
  - AC-1: 6 处已知矛盾清零。
  - AC-2: freely docs check-usage 可报告 stale=0。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 先清已知矛盾并建立基线检查，避免继续漂移。
- session_refs:
  - tool: codebuddy
  - session_id: current
