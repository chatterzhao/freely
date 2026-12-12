---
issue_id: I-20261210T081913Z-A
issue_path: docs/B2-docs/runtime/package-allowlist-commands/raw-20261210T081913Z/issues/I-20261210T081913Z-A.md
phase_state: completed
---

- issue_id: I-20261210T081913Z-A
- issue_path: docs/B2-docs/runtime/package-allowlist-commands/raw-20261210T081913Z/issues/I-20261210T081913Z-A.md

## Implementation Decision Note

- decision: allowlist 增加 tools/ 目录条目；parity checker 扩展为校验 runtime 字面引用的 tools 子目录文件是否被 allowlist 条目覆盖，未覆盖 fail-closed。
- why_this: 只补清单无法防止同类子目录遗漏再次发生；checker 既有「字面引用 ↔ allowlist」判据可直接复用，扩展候选集即可。
- alternatives_considered: ① 只补 allowlist——门禁盲区仍在；② 自动打包整个 workspace——违反 #4157；③ 把 tools 文件复制成顶层文件——制造第二真源。均未采用。
- boundary_non_goals: 不改其它打包清单；不放宽既有顶层文件断言；不自动包含整个 workspace。
- residual_risk: 其它未来自目录若被字面引用仍需扩展候选集；本轮聚焦 tools/（P0 实际故障面），由 AT-001/AT-002 与安装态 parity 输出兜底。
