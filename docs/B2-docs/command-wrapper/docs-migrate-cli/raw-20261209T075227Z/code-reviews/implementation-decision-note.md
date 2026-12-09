# Implementation Decision Note — I-20261209T075227Z-A

- issue_id: I-20261209T075227Z-A
- issue_path: docs/B2-docs/command-wrapper/docs-migrate-cli/raw-20261209T075227Z/issues/I-20261209T075227Z-A.md

## Implementation Decision Note
- decision: 新增 bin/docs 薄封装转发到既有 docs-migrate.py；bin/freely main case 增加一行 docs 派发。
- why_this: 实现与单测已落盘，唯一缺口是 CLI 可达性；薄封装与 bin/docs-validate 同构，零业务逻辑。
- alternatives_considered: (a) 重写 bash 迁移——第二套实现，否决；(b) 仅加 bin 不加派发——不满足 freely docs 验收，否决。
- boundary_non_goals: 不改 docs-migrate.py 语义；不新增 bash 迁移实现；不改门禁。
- residual_risk: docs-migrate.py scan 当前仅支持 --limit；issue 中 --field/--allowed 为后续扩展，本轮不动实现。
- test_gate_note: 3 条 AT RED→GREEN；既有单测回归；cross-platform gate 通过。
