---
candidate_id: C-20261208T152209Z-A
status: promoted
source_raw: raw-20261208T152209Z
created_at: 2026-12-08
milestone: M-20261208T152209Z-A
---
## C-20261208T152209Z-A: Python 依赖声明
- candidate_format_version: v2
- title: requirements.txt + check-python-deps
- milestone: M-20261208T152209Z-A
- status: promoted
- promoted_issue_id: I-20261208T152209Z-A
- promoted_issue_path: docs/B2-docs/runtime/python-deps/raw-20261208T152209Z/issues/I-20261208T152209Z-A.md
- design_verdict: 实现未完成
- anchor_refs: IL037O, requirements.txt, check_python_deps.py
- decision_reason: 隐含依赖未声明，干净机器 init 失败。
- next_action: RED→dev→GREEN→PR→merge。
- revisit_trigger: 依赖清单变更。
- non_goals: 不改 A2A server 实现；不自动 pip install（留给用户）。
- acceptance_criteria:
  - AC-1: requirements.txt 声明 a2a-sdk[http-server] 与 PyYAML。
  - AC-2: freely check-python-deps 输出 declared/missing。
  - AC-3: 契约测试通过。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 清单 + checker 提供明确诊断，不静默安装。
- session_refs:
  - tool: codebuddy
  - session_id: current
