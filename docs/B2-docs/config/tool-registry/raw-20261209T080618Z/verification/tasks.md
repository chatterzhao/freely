# Tasks — I-20261209T080618Z-A

- T-001：扩展 `docs/system/workspace/scripts/tests/test-acp-tool-config.py`，新增多元素 `acp.args` 用例（TC11）与单元素回归用例（TC12）；先在基线跑出 RED。
- T-002：修改 `docs/system/workspace/scripts/runtime/tool-registry-query.py:152`，list 输出由逗号 join 改为空白 join。
- T-003：在 test-pre-merge 工位同步 dev 提交，跑 `test-acp-tool-config.py` 与 `bin/test-all` 相关子集，填写 pre-tests 的 GREEN 证据。
- T-004：走 pr-create-guarded → pr-review-guarded → pr-merge-guarded → wt-close。

owner issue: docs/B2-docs/config/tool-registry/raw-20261209T080618Z/issues/I-20261209T080618Z-A.md
