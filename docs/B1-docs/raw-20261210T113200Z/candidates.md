# Candidates

## C-20261210T113200Z-A: governance-check 无 rg 时误报字段缺失

- candidate_format_version: v2
- title: governance-check 加 grep 兜底，消除 rg 缺失时的 6884 条误报
- status: promoted
- decision_reason: 16 处 `rg ... || fail` 无工具预检；rg 缺失时把含字段文件误报为缺字段，治理门禁失去可信度。
- next_action: 加带标记的 rg compat shim + RED/GREEN 测试 → pr-create → pr-review → pr-merge
- revisit_trigger: N/A（已 promote）
- design_verdict: bug（工具可用性未预检，检查设计正确）
- anchor_refs:
  - docs/system/workspace/scripts/quality/governance-check:47
  - docs/system/workspace/scripts/quality/governance-check:891
  - docs/CROSS_PLATFORM_CONTRACT.md
- acceptance_criteria:
  - governance-check 顶部有 BEGIN/END 标记的 rg 兼容 shim
  - rg 不在 PATH 时，shim 用 grep 正确执行 `-n` 与 `--fixed-strings` 存在性检查
  - 对确实含 `promoted_issue_path:` 的文件不再误报缺失
  - 16 处检查的 fail 条件与字段语义不变
  - 测试基线 RED、修复后 GREEN
- promotion_gate: B1 判定继续，无覆盖者
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: single-agent
  - summary: 平台镜像 + 源码直读证伪「字段缺失」，确认根因是 rg 不可用
  - verdict: pass
- promoted_issue_id: I-20261210T113200Z-A
- promoted_issue_path: docs/B2-docs/quality/governance-check/raw-20261210T113200Z/issues/I-20261210T113200Z-A.md
- milestone: M-20261210T113200Z-A
- session_refs: []
