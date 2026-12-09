---
issue_id: I-20261208T074051Z-A
issue_path: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/issues/I-20261208T074051Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T074051Z-A
- issue_path: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/issues/I-20261208T074051Z-A.md
## Implementation Decision Note
- decision: 新增 assert_legal_raw_close 只读 fail-closed 闸门，接入 5 个关单点；close-orphans 显式 require_b1=False；B1 skill 加收益引导。
- why_this: 平台评论不随仓库持久化，B1 终态记录才是可复现关单理由；读取失败 fail-closed。
- alternatives_considered: 字段门禁（补空文本绕过，否决）；只要求 develop 含产物（阻断 merge 前合法关单，否决）。
- boundary_non_goals: 不回填历史 raw；不改 raw_metadata_contract 约束；不改 reason 映射。
- residual_risk: promote-finalize 入口用 --promote-finalize 放宽 phase（平台写入仍由 close_platforms 严格 gate）。
