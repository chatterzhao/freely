---
issue_id: I-20261104T080152Z-A
issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/issues/I-20261104T080152Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261104T080152Z-A
- issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/issues/I-20261104T080152Z-A.md
## Implementation Decision Note
- decision: 修正 runtime 内联生成模板的合并链为 guarded 链，并新增生成物一致性回归测试接入 bin/test-all。
- why_this: 内联模板把 test-pre-merge-* 当 develop merge source，直接违反 LAWS:53；example 已正确，问题只在内联段漂移；加静态测试最小且能防复发。
- alternatives_considered: 生成器改为读 example 单一真源（改动大、易破 append 语义，否决）；仅改文本不加测试（无法防漂移，否决）。
- boundary_non_goals: 不改 skill 集合；不改 `freely init` 其它行为；不重构生成器结构。
- residual_risk: 测试锁「错链/缺 guarded 链/引用不存在 skill」三项，但不保证 example 与内联段措辞逐字一致（非本 issue 目标）。
