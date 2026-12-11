---
candidate_id: C-20261210T142020Z-A
status: promoted
source_raw: raw-20261210T142020Z
created_at: 2026-12-11
milestone: M-20261210T142020Z-A
---

## C-20261210T142020Z-A: milestone-close 执行位修复

- candidate_format_version: v2
- title: 让 bin/milestone-close 在全新 checkout 可执行
- status: promoted
- design_verdict: 实现未完成（bug），与 §0 一致
- anchor_refs:
  - git ls-files -s bin/milestone-close → 100644
  - bin/freely: exec "$ROOT_DIR/bin/milestone-close"
  - raw 复现 Permission denied
- decision_reason: 索引模式修复 + bin/freely bash 调用双保险，最小且可验证。
- next_action: B2 物化；dev 改索引模式与 wrapper；RED 测试锁定。
- revisit_trigger: 若 core.fileMode=true 环境，chmod 即可，但双保险仍有效。
- acceptance_criteria:
  - git ls-files -s bin/milestone-close → 100755
  - bin/freely 用 exec bash 调用 milestone-close
  - RED 测试基线 FAIL、修复后 PASS
- promotion_gate: 单文件模式 + wrapper 一行；RED 可锁定
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: self-audit
  - summary: 单一事实（index mode 100644）+ 复现证据；双保险修法最小。
  - verdict: pass
- promoted_issue_id: I-20261210T142020Z-A
- promoted_issue_path: docs/B2-docs/runtime/command-dispatch/raw-20261210T142020Z/issues/I-20261210T142020Z-A.md
- milestone: M-20261210T142020Z-A
- session_refs: []
