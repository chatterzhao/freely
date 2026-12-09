---
candidate_id: C-20261209T080853Z-A
status: promoted
source_raw: raw-20261209T080853Z
created_at: 2026-12-09
milestone: M-20261209T080853Z-A
---

## C-20261209T080853Z-A: 长路径安全 I/O

- candidate_format_version: v2
- title: 长路径安全 I/O（Windows MAX_PATH）
- status: promoted
- design_verdict: 实现偏差 + 契约缺失
- anchor_refs: raw 实测表（扩展长度前缀唯一可行；exists 静默 False）；CROSS_PLATFORM_CONTRACT 零命中；cross-platform-gate CP-001..007
- decision_reason: 契约补规则 + 共享 longpath_io + CP-008 rollout + docs-migrate 修复 + 深层真实路径用例；单点真源、可测、避免全仓一次性改造。
- next_action: B2 物化 → dev 实现 + 单测 → test → pr → merge
- revisit_trigger: 若扩展长度前缀在 POSIX 产生副作用则回退重审
- acceptance_criteria:
  - docs-migrate scan 在超长路径上不崩溃、不静默跳过（报 io_error）
  - 共享封装 exists() 对超长路径返回 True
  - CROSS_PLATFORM_CONTRACT 含路径长度规则；CP-008 有针对性单测
  - test-docs-migrate 原用例不回归 + 新增深层真实路径用例
- promotion_gate: 单测全绿 + cross-platform gate rc=0
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: raw 已排除替代路径方案；共享封装为最小可行真源方案
  - verdict: pass
- promoted_issue_id: I-20261209T080853Z-A
- promoted_issue_path: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/issues/I-20261209T080853Z-A.md
- milestone: M-20261209T080853Z-A
- session_refs: []
