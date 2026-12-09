---
candidate_id: C-20261209T104345Z-A
status: promoted
source_raw: raw-20261209T104345Z
created_at: 2026-12-09
milestone: M-20261209T104345Z-A
---

## C-20261209T104345Z-A: scan 排除 doing 标签并支持 label 参数

- candidate_format_version: v2
- title: scan 排除 doing 标签并支持 label 参数
- status: promoted
- design_verdict: 实现偏差
- anchor_refs: platform-adapter.py:1667（doing 来自 labels）；platform-adapter.py:2111（search-all 带 labels）；raw 验收三条
- decision_reason: 读通道三处 record 构造统一补 labels，scan 用纯函数过滤；默认排除 doing、显式 --label 覆盖，最小且可单测。
- next_action: B2 物化 → dev 实现 + 单测 → test → pr → merge
- revisit_trigger: N/A
- acceptance_criteria:
  - Gitee/GitHub 两侧 open issue record 都带 labels（含 REST 回退路径）
  - 默认 scan 候选排除带 doing 的 issue
  - `--label doing` 时能返回带 doing 的候选（显式 label 不再隐式排除 doing）
- promotion_gate: 纯函数过滤 + labels 提取单测全绿
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 三处 record 构造点与 scan CLI 入口确认；方案最小、可测，不碰 API 语义与分页有界性
  - verdict: pass
- promoted_issue_id: I-20261209T104345Z-A
- promoted_issue_path: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/issues/I-20261209T104345Z-A.md
- milestone: M-20261209T104345Z-A
- session_refs: []
