---
candidate_format_version: v2
source_raw: raw-20261204T120324Z
created_at: 2026-12-07
milestone: M-20261204T120324Z-A
---

# Candidates — raw-20261204T120324Z

## C-20261204T120324Z-A: GATE 1b 跨 raw 治理修复通道

- candidate_format_version: v2
- title: GATE 1b 跨 raw 治理修复通道（历史终态 raw 的窄豁免 + 回归测试）
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: `governance-merge-gate` GATE 1b（1297–1368 行）与 `_branch_raw_key()` 注释；`legacy_frontmatter_damaged` / `select_repair_only_paths`（565–596 行）；`test-governance-structural-repair-exemption.py`；`I-20261204T105048Z-B`「范围切分」
- decision_reason: GATE 1b 无条件拦截跨 raw 文档修复，而同文件注释与 105048Z 移交都认定该场景合法；governance-only 出路又禁止实现路径，形成死锁。必须给 gate 本身增加受支持的窄通道，不能绕过门禁。
- next_action: 新增 `cross_raw_governance_repair_reason` helper 并在 GATE 1b 接线；补 `test-cross-raw-governance-repair.py`（RED/GREEN + 反向守卫 + 接线断言）
- revisit_trigger: 需要豁免活跃 raw、需要按 capability owner 精细判定，或新增第二种终态语义时
- acceptance_criteria:
  - helper 对基线为 `dropped`/`absorbed` 且 `platform_state: closed`、修复后仍终态、`promoted_children` 未变的历史 raw 返回非空理由
  - 活跃 raw（proposed/open）、被改回活跃态、改动 promoted_children、平台未关闭四种负例均返回 None
  - GATE 1b 命中豁免时输出 warning 且不报 timestamp mismatch；活跃 raw 仍报原 error
  - 接线断言确认 GATE 1b 块实际调用该 helper（防止只定义不使用）
  - 测试 `test-cross-raw-governance-repair.py`：RED（基线缺 helper）→ GREEN（本工位）全绿
- promotion_gate: 上述测试 GREEN 且 GATE 1b 接线断言通过
- open_questions:
  - 093053Z 实物修正（raw/I-*/milestone）作为本通道验证后的后续增量，不在本次最小切片内
  - linked I-* 文档的父 raw 终态解析属后续增强；本次切片只覆盖 raw issue 文档
- acceptance_reviews:
  - reviewer: self-audit
  - mode: plan-subagent
  - summary: 对照 GATE 1b 1297–1368 行、`legacy_frontmatter_damaged` 死锁注释与 105048Z 移交边界，确认缺口真实且可在单文件内以 helper 收敛
  - verdict: pass
- promoted_issue_id: I-20261204T120324Z-A
- promoted_issue_path: docs/B2-docs/gate/cross-raw-governance/raw-20261204T120324Z/issues/I-20261204T120324Z-A.md
- milestone: M-20261204T120324Z-A
- session_refs: []
