---
candidate_id: C-20261104T080152Z-A
status: promoted
source_raw: raw-20261104T080152Z
created_at: 2026-12-08
milestone: M-20261104T080152Z-A
---
## C-20261104T080152Z-A: 修正生成 AGENTS 的合并链并加回归守卫

- candidate_format_version: v2
- title: 生成 AGENTS 引导文本合并链与 LAWS 对齐 + 一致性测试
- milestone: M-20261104T080152Z-A
- status: promoted
- promoted_issue_id: I-20261104T080152Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/issues/I-20261104T080152Z-A.md
- design_verdict: 实现偏差
- anchor_refs: docs/LAWS.md:53, AGENTS.md:100-105, runtime/freely:8784, test-guidance-text-single-source.py
- decision_reason: 内联模板合并链与 LAWS 冲突且无回归守卫；修文本 + 加一致性测试最小且根治。
- next_action: RED→dev→GREEN→PR。
- revisit_trigger: 生成 AGENTS 模板真源或 LAWS 合并链规则变化。
- non_goals: 不改 skill 集合（已由既有测试守）；不把生成器重构为读 example；不改运行时行为。
- acceptance_criteria:
  - AC-1: runtime 内联模板合并链为 guarded 链，且不出现 `test-pre-merge-* → develop`。
  - AC-2: 生成/模板文本中引用的 skill 名均存在于 docs/system/workspace/skills/。
  - AC-3: 不出现 retired skill 名 `freely-fix-execution` / `freely-feature-execution` 与 `--skill` 旧参。
  - AC-4: 新增回归测试接入 bin/test-all（CORE+CI_CORE）。
- promotion_gate: self-review pass。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实（LAWS:53 明确禁止），修文本 + 加守卫最小可控。
- promoted_issue_id: I-20261104T080152Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/issues/I-20261104T080152Z-A.md
- milestone: M-20261104T080152Z-A
- session_refs:
  - tool: deepseek-harness
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
