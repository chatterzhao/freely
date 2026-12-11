---
issue_id: I-20261210T082550Z-A
issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/issues/I-20261210T082550Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T082550Z-A
- issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/issues/I-20261210T082550Z-A.md

## Implementation Decision Note

- decision: 抽取 `sync_project_tooling_from_source` 到 `scripts/runtime/lib/tooling-sync.sh`，`cmd_init` 与 `cmd_sync_tooling` 复用；`cmd_init` 非 self-host 时在 `init complete` 前调用。
- why_this: 修 bug 且顺带让 over-budget 的 monolith 只减不增；单函数单一真源，init 复用而非重写。
- alternatives_considered: B 只加调用不抽取（违反 check-runtime-size「只许变小」）；C 不改 init 靠手动 sync-tooling（不解决 bug）。
- boundary_non_goals: 不改 commands.md/tool-registry；不处理其它 init 已知 bug；self-host 不重复复制。
- residual_risk: 抽取后函数依赖的 monolith helper 需在同 shell 上下文可见（source 方式保留）；`cp source_cfg target_cfg` 在 self-host 下会 cp 同文件，须在 cmd_init 调用处用 self-host 判定保护。