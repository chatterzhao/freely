---
candidate_id: C-20261212T081731Z-A
status: promoted
source_raw: raw-20261212T081731Z
created_at: 2026-12-12
milestone: M-20261212T081731Z-A
---

## C-20261212T081731Z-A: 重命名 freely-test-execution → freely-test-GREEN-execution

- candidate_format_version: v2
- title: GREEN 阶段 skill 命名对称化（RED/GREEN）
- status: promoted
- design_verdict: 设计不完整
- anchor_refs:
  - docs/system/workspace/skills/skill-map.yaml「"red": "freely-test-RED-execution" / "green": "freely-test-execution"」
  - docs/system/workspace/skills/freely-test-execution/SKILL.md「loop: green」+ 描述「TDD GREEN 阶段」
  - bin/check-skill-frontmatter「skill-frontmatter: ok (33 skills, 12 loops)」
- decision_reason: RED skill 名含 RED，GREEN skill 名不含 GREEN，仅靠 loop: green 区分；对称改名可名实一致且不改变职责/loop 语义。
- next_action: B2 物化 I-* + pre-tests（断言旧名消失 / 新名存在 / 门禁通过）→ RED → dev 应用重命名 → GREEN
- revisit_trigger: 若上游采用统一 skill 命名规范（如全部带 loop 阶段后缀），并入该规范
- acceptance_criteria:
  - 目录名、frontmatter name、skill-map key 与 "green" 映射全部为 freely-test-GREEN-execution
  - bin/check-skill-frontmatter 通过（33 skills, 12 loops）
  - 除历史测试证据 .log 与 gitignored 生成快照外，仓库内无旧名 freely-test-execution 残留
- promotion_gate: B2 pre-tests 可执行且覆盖上述验收；RED 能真实复现旧名存在
- open_questions: []
- acceptance_reviews:
  - reviewer: claude (subagent)
  - mode: plan-subagent
  - summary: 确认 RED/GREEN 命名不对称，重命名方向正确，影响面已在 §0 列全
  - verdict: pass
- promoted_issue_id: I-20261212T081731Z-A
- promoted_issue_path: docs/B2-docs/skills/test-green-rename/raw-20261212T081731Z/issues/I-20261212T081731Z-A.md
- milestone: M-20261212T081731Z-A
- session_refs: []
