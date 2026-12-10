---
issue_id: I-20261210T050124Z-A
issue_path: docs/B2-docs/ibm/b2-governance/raw-20261210T050124Z/issues/I-20261210T050124Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T050124Z-A
- issue_path: docs/B2-docs/ibm/b2-governance/raw-20261210T050124Z/issues/I-20261210T050124Z-A.md

## Implementation Decision Note

- decision: `scaffold_linked()` 的「验收」章节正文改用已接收的 `pre_tests_path`（仓库根相对），并在 `test-meta-scaffold.py` 增加断言锁定
- why_this: `pre_tests_path` 已是 frontmatter 唯一真源，正文复用可彻底消除不可达相对路径与双源；改动单点、无副作用
- alternatives_considered: ① 写 `../verification/pre-tests.md` 相对路径（引入第二套推导，跨工位易错）；② 仅批量改历史 154 文档（治标不治本且噪声大）
- boundary_non_goals: 不批量回填历史 I-* 文档；不改 frontmatter 及其它章节；不改门禁判据
- residual_risk: 历史文档仍含旧写法（已在 candidate 记录 future trigger）；新建文档由测试锁定不会回归