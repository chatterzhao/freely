# Candidates

## C-20261211T180818Z-A: scan 终态误报 —— dropped（前提被推翻）
- candidate_format_version: v2
- title: scan 把终态 raw 列为 ready（误报）
- status: dropped
- design_verdict: dropped
- decision_reason: scan 已有 RAW_TERMINAL_PHASES 分类；现象为并发 completion 竞态，非 scan 缺陷
- anchor_refs: task-lifecycle-scan.py:1154; git commits e2afd1eb1/d65f83b2c
- next_action: dropped 收口
- revisit_trigger: 若复现「scan 后无并发合并仍列终态 raw」再立项
- acceptance_criteria: []
- promotion_gate: N/A（dropped）
- open_questions: []
- accepted_reviews: []
