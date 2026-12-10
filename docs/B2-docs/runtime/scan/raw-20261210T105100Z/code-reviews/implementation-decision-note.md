---
issue_id: I-20261210T105100Z-A
issue_path: docs/B2-docs/runtime/scan/raw-20261210T105100Z/issues/I-20261210T105100Z-A.md
phase_state: completed
---

- issue_id: I-20261210T105100Z-A
- issue_path: docs/B2-docs/runtime/scan/raw-20261210T105100Z/issues/I-20261210T105100Z-A.md

## Implementation Decision Note

- decision: 在 `_detect_station` 把 `1c_platform_only` 归入 `B1_proposed`，并在 1c 循环用 `all_keys` 成员判定去重，消除与主循环 `1a_fresh` 的双报
- why_this: `all_keys` 已包含全部平台 key（平台 key ∪ 本地 raw ∪ worktree），1c 循环只处理平台 key，成员判定天然覆盖主循环产出；改动最小、不删代码路径
- alternatives_considered: ① 直接删除 1c 循环（更彻底但可能误删隐藏消费方）；② 只改路由不改去重（双报仍残留 total 翻倍）；③ 在 Manager 侧二次去重（治标且分散职责）
- boundary_non_goals: 不改变 platform_close / i_non_terminal / milestone 收口等其它 station；不重写 scan 架构
- residual_risk: 若未来 1c 场景脱离主循环（all_keys 不再覆盖），去重可能漏报；由单测 + 集成测试兜底