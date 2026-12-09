# PRD: doc_schema 解析 YAML 块序列

## Goal
`doc_schema.load_schema()` 正确解析 YAML 块序列：`key:` 后无行内值时初始化空列表，使后续 `- item` 行可追加；行内数组解析行为不变。恢复 `pretests-gate --require-adequacy` 的真实判定（此前恒失败）。

## 实现方案
1. `docs/system/workspace/scripts/quality/doc_schema.py:load_schema`：空值 key 写 `out[key] = []`；其余分支不变。
2. 回归/新增断言：`docs/system/workspace/scripts/tests/test-doc-schema.py` 增加块序列用例（4 个键的精确列表 + 行内数组不变 + 原 4 用例不回归）。
3. 功能级单测：`docs/system/workspace/scripts/tests/unit/test-doc-schema-block-seq-01.py`。

## Dev-Loop Handoff
- RED：块序列键返回 `''` → 断言失败。
- GREEN：4 个键返回精确列表；原 4 用例通过；`pretests-gate --require-adequacy` 对含 v2 字段的既有 pre-tests 返回 0。
