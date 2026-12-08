# Implementation Decision Note — raw-20261205T142407Z

- issue_id: I-20261205T142407Z-A
- issue_path: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/issues/I-20261205T142407Z-A.md

## Implementation Decision Note

- decision: 在 guarded merge 的 dry-run 与 staged tree 上调用 canonical projection verifier，漂移即 fail-closed；并用 `freely projections record` 刷新当前 projection.lock。
- why_this: 084654Z 改了 wt-create/wt-close 真源却未刷新锁，develop 1e1510960 的 `freely projections verify` 报 2 处漂移，全量 CI 3 failed；已有 verifier 没有接入 merge 门禁。
- alternatives_considered: 只手工刷锁能救当前基线但不能防复发；删除投影断言会降低门禁强度；二者均否决。
- boundary_non_goals: 不改 `projection_verify.py` 算法；不手改 `bin/wt-*` shim；不删弱化既有 CI_CORE 断言。
- residual_risk: 回归测试以 gate 契约和 canonical verifier 为锚点；更复杂的多分支并发合并场景仍由既有 merge lock/consistency 门禁覆盖。
