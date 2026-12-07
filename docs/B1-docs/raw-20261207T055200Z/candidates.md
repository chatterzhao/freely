---
candidate_id: C-20261207T055200Z-A
status: promoted
source_raw: raw-20261207T055200Z
created_at: 2026-12-07
milestone: M-20261207T055200Z-A
---

## C-20261207T055200Z-A: GitHub raw 搜索传输失败不得伪造为副本缺失

- candidate_format_version: v2
- title: search_raw_issue 传输失败返回 None 并补 REST 回退
- milestone: M-20261207T055200Z-A
- status: promoted
- promoted_issue_id: I-20261207T055200Z-A
- promoted_issue_path: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/issues/I-20261207T055200Z-A.md
- design_verdict: 实现偏差（契约要求不确定→unknown，实现伪造成 missing）
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform-adapter.py:463-490（search_raw_issue）
  - docs/system/workspace/scripts/sync/platform-adapter.py:1414-1430（_discover_one：unknown vs missing）
  - docs/system/workspace/scripts/sync/platform-adapter.py:603-640（_open_issue_records_via_rest）
  - docs/system/workspace/scripts/tests/test-platform-adapter-github-rest-fallback.py
- decision_reason: 沿用既有 REST 回退 seam；传输失败返回 None 让 _retry_read 重试并让 _discover_one 产出 unknown/degraded；只有 REST 确认空结果才返回空 matches。
- next_action: B2 物化 pre-tests，RED 用 stub 复现 GraphQL rc≠0 被判 missing，dev 补回退，GREEN 断言回退命中与双失败→None。
- revisit_trigger: GitHub 取消 GraphQL；或 search 端点语义变化。
- non_goals: 不改 missing 对 verified absence 的语义；不改门禁 fail-fast；不改 Gitee handler。
- acceptance_criteria:
  - AC-1（RED/GREEN）：stub `gh issue list` rc=1 + TLS timeout、`gh api` REST 返回命中 → `search_raw_issue` 返回该 issue（含 matches）。
  - AC-2：GraphQL 与 REST 均失败 → `search_raw_issue` 返回 None（不得返回空 matches）。
  - AC-3：REST 确认空结果 → 返回 `{"matches": []}`（verified absence 保持 missing）。
  - AC-4：`_discover_one` 对 None 产出 status=unknown（degraded），对空 matches 产出 missing。
  - AC-5：既有 test-platform-adapter-github-rest-fallback.py 与 related adapter tests 不回归。
- promotion_gate: 独立 self-review pass；RED 可复现、GREEN 可复跑。
- open_questions:
  - REST 搜索使用 `gh api search/issues?q=...`，需与 `is_identity_title` 过滤保持一致（title-only identity）。
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 根因与既有 REST 回退先例一致；AC 区分传输失败/确认缺失两种语义，不削弱门禁。
- promoted_issue_id: I-20261207T055200Z-A
- promoted_issue_path: docs/B2-docs/gate/github-search-transport-fallback/raw-20261207T055200Z/issues/I-20261207T055200Z-A.md
- milestone: M-20261207T055200Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
