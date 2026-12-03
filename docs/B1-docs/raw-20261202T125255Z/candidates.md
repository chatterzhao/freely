# Candidates — raw-20261202T125255Z

## C-20261202T125255Z-A

- source: docs/B1-docs/raw-20261202T125255Z/brainstorms.md
- promoted_issue_path: docs/B2-docs/gate/metadata-skeleton/raw-20261202T125255Z/issues/I-20261202T125255Z-A.md
- decision: accept
- design_verdict: 实现不完整（真源已存在，缺生成/检查/修复入口）
- anchor_refs:
  - `docs/system/workspace/scripts/lifecycle/raw_metadata_contract.py`
  - `docs/system/workspace/scripts/sync/issue_create_contract.py:203-217`
- acceptance_criteria:
  1. `freely meta scaffold raw` 生成的骨架通过 raw_metadata_contract 校验，含门禁要求的全部章节。
  2. `freely meta check` 检测 frontmatter/body 投影表漂移、非法 kind/phase、IDN 缺字段；默认零误报（存量不进门禁信号）。
  3. `freely meta sync` 从 frontmatter 一键修复投影表，正文其余字节不变。
  4. IDN/PR-review/pre-tests 骨架含门禁检查的全部字段；CI_CORE 69 成员不变。
