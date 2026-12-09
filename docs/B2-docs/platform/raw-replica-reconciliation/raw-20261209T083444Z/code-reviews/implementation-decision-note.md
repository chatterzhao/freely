# Implementation Decision Note — I-20261209T083444Z-A

- issue_id: I-20261209T083444Z-A

## Implementation Decision Note

- decision: 从根因修复副本发现：`_gitee_find_by_local_id` 跨状态（`--state all`）分页搜索；门禁新增 `unregistered_replica` 独立诊断并 fail-closed；把标题匹配与未登记诊断抽为 `replica_registry.py` 纯函数以便两端共用与单测。不触动 reconcile 的 labels 比较语义。
- why_this: 死锁根因是「已关闭/陈旧副本搜不到 → update skipped → 永不刷新」。放宽搜索范围即可让既有 `issue-sync update` 真正修复 reconcile（suggested_command 变诚实），且无需改动高风险的 labels 比较逻辑（该逻辑已由 `fingerprint_no_labels` 缓解 labels 双源）。未登记诊断把沉默 skipped 变成可判定事实。
- alternatives_considered: (A) 门禁侧放宽 labels 比较——掩盖真实陈旧，否决；(B) 新增人工 register-replica 命令——需人工，否决；(C) 只改诊断不改写侧——死锁仍在，否决。最终 A 写侧跨状态 + 读侧诊断。
- boundary_non_goals: 不改 reconcile labels 比较语义/`fingerprint_no_labels`；不新增人工登记命令；不放宽门禁强度；不主动对生产已关闭 issue 做写操作（仅在测试工位只读冒烟）。
- residual_risk: 全状态分页搜索增加 Gitee 读调用（最多 30 页 × 100），只在 update/reconcile 路径触发，可接受；gitee 标题若丢失 `[RAW-key]` 标识仍需人工资化（已由 non_canonical_title 诊断覆盖）。
