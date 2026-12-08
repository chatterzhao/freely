# PRD: I-20261104T080033Z-A A2A 文档契约对齐

## Goal
让 A2A 能力文档与 runtime 实现可机器校验地一致。

## 方案
1. Agent Card schema 拆出 `agent-card.schema.json`，Markdown 引用并保持同步。
2. `protocol-design.md` 实现状态清单逐项标注真实代码符号。
3. `exit-kind-mapping.md` 澄清内部 `exit_kind` 参数与 A2A Task state 的语义差异。
4. 契约测试 `test-a2a-doc-contract.py` 纳入 `bin/test-all` 覆盖的测试目录。

## Dev-Loop Handoff
测试先行（RED 已确认三项失败），实现后 GREEN，再走 test-pre-merge 与 PR 门禁。
