# Tasks — I-20261210T050107Z-A

- issue_id: I-20261210T050107Z-A
- pre_tests_path: docs/B2-docs/platform/issue-parity/raw-20261210T050107Z/verification/pre-tests.md

## 任务分解

- [x] A1（RED）：新增 `test-linked-platform-title.py`，断言 `platform_title` 新格式 + 历史剥离 + scaffold issue_title；在修复前确认 RED（AT-001）。
- [x] A2（dev）：`raw_title_contract.platform_title()` 非 raw 分支改为 `f"[{lid}]: {title}"`，剥离 title 中 `{lid}: ` 前缀。
- [x] A3（dev）：`meta_scaffold.scaffold_linked()` frontmatter 增加 `issue_title: <纯标题>`，H1 保留 ID。
- [x] A4（dev）：更新 `test-raw-title-normalize.py` / `t-raw-title-normalize-01.sh` 旧格式 fixture 为新格式（AT-003）。
- [x] A5（GREEN）：dev 工位跑全部测试通过；跨平台门禁通过（AT-002）。
- [x] A6（test）：merge 到 test-pre-merge 工位，执行 pre-tests 全绿，写实际输出与证据文件。
- [x] A7（PR）：pr-create-guarded → pr-review-guarded → pr-merge-guarded → wt-close。
