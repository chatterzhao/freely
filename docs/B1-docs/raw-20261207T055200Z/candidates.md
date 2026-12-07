---
candidate_id: C-20261207T055200Z-A
status: promoted
source_raw: raw-20261207T055200Z
created_at: 2026-12-07
milestone: M-20261207T055200Z-A
---

## C-20261207T055200Z-A: search_raw_issue 传输失败返回 None

- candidate_format_version: v2
- title: GH search_raw_issue rc!=0 返回 None（unknown/重试），rc==0 空匹配才 missing
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: platform-adapter.py:479-491（未查 rc）；platform-adapter.py:1416（unknown never missing 语义）；_discover_one missing 判定
- decision_reason: 最小对齐 unknown/retry 语义；REST 回退留后续 enhancement。
- next_action: B2 物化 I-20261207T055200Z-A：search_raw_issue 加 rc!=0 → return None；新增回归测试；RED→dev→GREEN。
- revisit_trigger: 若 REST 回退（issue 建议 3）确有需求，另开 issue。
- acceptance_criteria:
  - 传输失败（rc!=0）返回 None，_discover_one 报 unknown 而非 missing。
  - 真空匹配（rc==0 空列表）仍 missing（安全）。
  - 回归测试 RED 红、修复后绿。
- promotion_gate: 修复 + 测试通过；真 missing 检出不削弱。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核 search 读语义与 _discover_one 映射，确认实现偏差、Option A 最小。
    verdict: pass
- promoted_issue_id: I-20261207T055200Z-A
- promoted_issue_path: docs/B2-docs/platform/gh-search-transport-not-missing/raw-20261207T055200Z/issues/I-20261207T055200Z-A.md
- milestone: M-20261207T055200Z-A
- session_refs: []