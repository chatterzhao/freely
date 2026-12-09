---
candidate_id: C-20261209T035424Z-A
status: promoted
source_raw: raw-20261209T035424Z
created_at: 2026-12-09
milestone: M-20261209T035424Z-A
---
# Candidates

## C-20261209T035424Z-A: availability-manager references 断链修复
- candidate_format_version: v2
- title: 修复 SKILL.md 4 处 references 断链并补引用完整性校验
- status: promoted
- design_verdict: bug
- anchor_refs:
  - raw issue 验收断言「4 处引用 test -e 通过 / grep 旧名零命中」
  - governance-merge-gate「allowed_paths 单一真源，SKILL.md 不在白名单」
  - 同类先例 docs/B2-docs/skills/skill-merge-compat/raw-20261111T083905Z
- decision_reason: 删并改名未同步正文引用，8 处旧名指向不存在文件；改指 merged-* 真实路径即可，无需删段落或造副本。
- next_action: B2 → RED → dev → GREEN → PR → merge → wt-close
- revisit_trigger: 若 4 处引用已全部指向真实文件且 grep 旧名零命中
- non_goals: 不改 SKILL.md 逻辑话术；不新建副本文件；不扩展到其他 skill
- acceptance_criteria:
  - AC-1: SKILL.md 第 179-182 / 201-204 行 4 处引用均指向 `references/merged-*.md`
  - AC-2: 每个被引用文件 `test -e` 通过
  - AC-3: `grep` 旧名（4 个）在 SKILL.md 零命中
  - AC-4: 补一条引用完整性校验测试（遍历 SKILL.md 引用，断言全部可解析）
- promotion_gate: B2 齐备 + RED 先于实现 + GREEN 全绿
- open_questions: []
- acceptance_reviews:
  - reviewer: self
  - mode: self-review
  - verdict: pass
  - summary: B0 广搜确认断链属实且无重复 owner；Option B/C 反设计被排除
- promoted_issue_id: I-20261209T035424Z-A
- promoted_issue_path: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/issues/I-20261209T035424Z-A.md
- milestone: M-20261209T035424Z-A
- session_refs: []
