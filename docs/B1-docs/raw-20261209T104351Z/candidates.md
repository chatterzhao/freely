---
candidate_id: C-20261209T104351Z-A
status: promoted
source_raw: raw-20261209T104351Z
created_at: 2026-12-09
milestone: M-20261209T104351Z-A
---

## C-20261209T104351Z-A: scan 平台 issue 只按标题区分 [RAW-*]/[I-*]

- candidate_format_version: v2
- title: scan 平台 issue 只按标题区分 [RAW-*]/[I-*]
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: platform-adapter.is_identity_title（标题前缀身份）；task-lifecycle-scan.py:381/810/828/1072
- decision_reason: 身份应只来自标题前缀；body 里的 raw 引用是内容而非身份。抽 `platform_issue_raw_key` 统一 4 处调用，最小改动、可单测。
- next_action: B2 物化 → dev 实现 + 单测 → test → pr → merge
- revisit_trigger: N/A
- acceptance_criteria:
  - 平台 issue 归 raw 只读标题，不扫 body
  - `[I-*]` 平台 issue 不产生任何 raw 候选/错绑
  - `[RAW-*]` 正常匹配；无前缀旧标题做 title-only raw-* 回退
- promotion_gate: 纯函数 + `_build_raw_key_index` 单测全绿
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 根因（body 参与身份）与 4 处调用点确认；方案最小、可测
  - verdict: pass
- promoted_issue_id: I-20261209T104351Z-A
- promoted_issue_path: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104351Z/issues/I-20261209T104351Z-A.md
- milestone: M-20261209T104351Z-A
- session_refs: []
