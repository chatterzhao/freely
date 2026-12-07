# PRD — I-20261129T084727Z-A

## Goal

让三个 B2 reference 文档引用到真实存在的 testing evidence ladder 真源，并以回归测试防漂移。

## 实现方案

1. 三处引用替换为 `docs/B2-docs/ibm/red-green/raw-20260325T033300Z/prd.md`。
2. 新增 `tests/test-b2-evidence-ladder-refs.py`（AT-001 路径存在、AT-002 五级名）。

## Dev-Loop Handoff

- 改动：3 个 reference 文件 + 新增测试脚本。
- RED：AT-001 引用路径不存在失败；AT-002 安全通过。
- GREEN：AT-001 通过。
- 验收见 `verification/pre-tests.md`。