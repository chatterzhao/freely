# Candidates — raw-20261202T060341Z

## C-20261202T060341Z-A

- source: docs/B1-docs/raw-20261202T060341Z/brainstorms.md
- promoted_issue_path: docs/B2-docs/gate/ci-machine-nested/raw-20261202T060341Z/issues/I-20261202T060341Z-A.md
- decision: accept
- acceptance_criteria:
  1. CI_CORE 名单与数量不变（69）。
  2. `bin/test-all --ci` 不再启动嵌套全量套件。
  3. Windows test-pre-merge 工位 `bin/test-all --ci` rc=0，且原抖动用例不再因嵌套负载失败。
