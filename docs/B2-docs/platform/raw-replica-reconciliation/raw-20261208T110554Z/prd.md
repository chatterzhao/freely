# PRD: raw replica state 投影修复
## Goal
修复 phase_state 被误用为平台 state 投影导致的 pr-create / 关单死锁。
## 实现方案
1. `_local_record` 的 state 取 `platform_state`，缺失时回退 `phase_state`。
2. 补契约测试覆盖新映射、legacy 回退、平台事实比较不回归。
## Dev-Loop Handoff
RED：断言旧实现用 phase_state 必失败。dev：改一行映射。GREEN：契约测试与真实 gate 全绿。
