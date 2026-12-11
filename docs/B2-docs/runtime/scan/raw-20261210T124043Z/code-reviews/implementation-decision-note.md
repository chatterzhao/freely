---
issue_id: I-20261210T124043Z-A
issue_path: docs/B2-docs/runtime/scan/raw-20261210T124043Z/issues/I-20261210T124043Z-A.md
phase_state: completed
---

- issue_id: I-20261210T124043Z-A
- issue_path: docs/B2-docs/runtime/scan/raw-20261210T124043Z/issues/I-20261210T124043Z-A.md

## Implementation Decision Note

- decision: 新增 `linked_parent_raw_key()` 从 promoted_from / source_raw / I-* 名称解析父 RAW key；I-* 非终态时先查父状态，父为 absorbed、非终态、有 active worktree 或父子关系不可考证则跳过，仅在父已真正终结（dropped 且无在研子项/工位）时仍上报 2a_non_terminal。
- why_this: B1 SKILL.md:54 明确 absorbed 是「诉求已被 I-* 承接」的交接语义，不是工作完成；I-* in_dev 是正常在研态。scan 不得另造「非终态=错位」的第二判定。
- alternatives_considered: ① 直接删除 I-* 循环——会漏报真孤立错位；② 在 Manager 侧过滤——违反单一判定点、形成第二套语义；③ 只把 I-* 标成终态——伪造状态、破坏生命周期。三者均未采用。
- boundary_non_goals: 不改 LINKED_TERMINAL_PHASES / RAW_TERMINAL_PHASES；不改任何门禁；不实现独立孤儿 I-* 扫描；不删除既有上报路径。
- residual_risk: 父 RAW 文档缺失时保守跳过（不造假任务），孤立 I-* 需由后续专门扫描发现；本轮以 AT-001/AT-002 与真实项目 scan 复验兜底。
