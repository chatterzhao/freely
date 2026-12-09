# Implementation Decision Note — I-20261209T084620Z-A

- issue_id: I-20261209T084620Z-A
- issue_path: docs/B2-docs/quality/doc-schema/raw-20261209T084620Z/issues/I-20261209T084620Z-A.md

## Implementation Decision Note

- decision: `load_schema` 遇到 `key:` 空值时初始化 `[]`，使后续 `- item` 行可追加；行内数组分支不变。
- why_this: schema 契约是唯一真源；消费端 pretests-gate 从 schema 派生字段，解析器补齐块序列语法即可恢复真实门禁。
- alternatives_considered: (A) pretests-gate 恢复硬编码常量——制造第二套语义，否；(B) 改用完整 YAML 库——引入依赖且扩大改动面，否；(C) 只在本 issue 的 pre-tests 加行内数组——治标，否。
- boundary_non_goals: 不改 schema YAML；不改门禁判据/枚举；不改其他解析器行为。
- residual_risk: 空值 key 若本意是标量空串会被当列表；当前 schema 中空值 key 均为块序列，已用真实 schema 全量核对。
