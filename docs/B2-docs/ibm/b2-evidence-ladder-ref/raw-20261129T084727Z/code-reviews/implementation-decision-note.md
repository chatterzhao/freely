# Implementation Decision Note — I-20261129T084727Z-A

- issue_id: I-20261129T084727Z-A

## Implementation Decision Note

- decision: 三处 B2 reference 改指 canonical `docs/B2-docs/ibm/red-green/raw-20260325T033300Z/prd.md`，并加链接路径回归测试。
- why_this: 能力真源已存在且语义完整，仅引用路径漂移；指向唯一真源 + 测试最小且根治，不复制语义。
- alternatives_considered: (1) 在声明路径物化文档——第二套真相；(2) 移动真源目录——破坏 raw-keyed 结构，影响大。
- boundary_non_goals: 不改 target prd.md 语义；不移动目录；不复制内容。
- residual_risk: 若真源未来移动，回归测试会失败提醒同步；本 raw 的 revisit_trigger 已记录。
- verdict: pass