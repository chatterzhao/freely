---
issue_id: I-20261209T080618Z-A
issue_path: docs/B2-docs/config/tool-registry/raw-20261209T080618Z/issues/I-20261209T080618Z-A.md
phase_state: in_dev
---

- issue_id: I-20261209T080618Z-A

## Implementation Decision Note

- decision: 查询层 list 输出由逗号 join 改为空白 join；运行时两侧不动。
- why_this: `freely` 的 `read -ra` 与 `acp-bridge.py` 的 `.split()` 已按空白拆分，是既有消费协议；查询层是唯一不一致的生产端，单点修复回归面最小。
- alternatives_considered: (A) 运行时改显式数组协议（NUL 分隔 / 重复 `--acp-arg`）— 需同时改 3 处、扩大回归面，超出 raw boundary；(B) 查询层对 `acp.args` 特判 — 引入字段特例，长期漂移风险更高。两者均否决。
- boundary_non_goals: 不改 `freely` / `acp-bridge.py`；不引入字段特例；不改 registry 文件；元素含空格的既有隐式约定不变。
- residual_risk: 含空格的单个参数元素仍会被拆开，但这是既有约定，本次未扩大；若未来需要支持，应另开 raw 走显式数组协议。
