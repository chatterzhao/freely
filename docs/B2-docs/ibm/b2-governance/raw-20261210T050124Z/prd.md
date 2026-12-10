# PRD: I-* 模板验收章节使用 pre_tests_path 真源

- issue_id: I-20261210T050124Z-A

## Goal

`freely meta scaffold linked` 生成的 I-* 正文「验收」章节链接到可达的 `pre_tests_path`，消除硬编码不可达相对路径与双源。

## 实现方案

- `meta_scaffold.py::scaffold_linked()`：正文 `## 验收` 使用 `pre_tests_path`（仓库根相对）。
- 测试：`test-meta-scaffold.py` linked 段新增断言。

## Dev-Loop Handoff

- 分支：`fix/raw-20261210T050124Z-pretests-link-path`
- 测试命令：`python3 docs/system/workspace/scripts/tests/test-meta-scaffold.py`
- 关键点：`scaffold_linked` 的 `pre_tests_path` 变量在 `body` 构造前已完成默认值补齐，可直接引用。