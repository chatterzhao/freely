# Implementation Decision Note: I-20261211T142429Z-A
- issue_id: I-20261211T142429Z-A
- verdict: pass

## decision
- decision: harness_config._capabilities 在 handshake_supported=false 时返回 unsupported 三能力并标注 acp_handshake=false。

## why_this
- why_this: 与 harness_status 形成第二套语义，导致 harness_select validate 假 satisfied 误委派。

## alternatives_considered
- alternatives_considered: 删 harness_config（影响 harness_select，否决）；抽取公共能力函数（改动面过大，延后）；就地对齐判据（采纳）。

## boundary_non_goals
- boundary_non_goals: 不改 registry 声明；不改 acp-bridge 握手实现；不改 pr-review 流程。

## residual_risk
- residual_risk: 两个函数仍各自实现判据，未来新增能力字段需同步；已由 AT-001 双向断言覆盖当前字段。
