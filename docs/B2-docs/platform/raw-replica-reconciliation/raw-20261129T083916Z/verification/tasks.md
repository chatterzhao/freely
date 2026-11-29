# Tasks: I-20261129T083916Z-A

owner issue: `I-20261129T083916Z-A`
pre-tests: `docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/pre-tests.md`

| # | 任务 | 覆盖 AT | 交付物 |
|---|---|---|---|
| T1 | 新增 `docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py`（adapter stub + effect stub + 结构断言） | AT-001 / AT-002 / AT-003 | 测试 |
| T2 | 跑 RED：确认 reason 透传、kind 位、reason 白名单在基线失败并留证 | AT-001..003 | 证据 |
| T3 | `raw_lifecycle_effects.py` 新增 `_PLATFORM_CLOSE_REASONS` + `_close_reason_for()`，`close_platforms()` 传 kind/reason | AT-002 | 模块改造 |
| T4 | `platform-adapter.py` 新增 `_CLOSE_REASONS` + `_close_reason_arg()`，`close-local-id` / `close-local-ids` 读取并透传 reason | AT-001 / AT-003 | 模块改造 |
| T5 | `bin/issue-sync.d/cmd-close.sh:157` 纠正 kind 位并补 reason 位 | AT-003 | 命令改造 |
| T6 | `raw_lifecycle_effects.py` linked 路径显式传 `"linked"` | AT-003 | 模块改造 |
| T7 | 复跑 GREEN：`test-close-reason-phase-aware.py` 27/0 绿，写 test-evidence | AT-001..003 | 证据 |
| T8 | **RED 阶段事实纠正**：用 adapter `fetch` 核实六份副本已于 2026-11-26 CLOSED，修正 B1/B2 的「仍 OPEN」前提 | AT-004 | 文档纠正 |
| T9 | 逐条执行 `freely issue-sync close` 认证三条 dropped raw 的本地 `platform_state` | AT-004 | 真实平台证据 |
| T10 | fresh `freely task-source-scan --json` 确认三条 key 零 mismatch / 零 batch | AT-004 | 证据 |
| T11 | 回填 pre-tests 的 actual_RED_output / actual_output / evidence_file / red-green-status | AT-001..004 | 文档 |
| T12 | 跑既有相关回归（close-orphans command/batch、issue-sync close-linked、wt-close platform-truth） | 全部 | 证据 |

- [x] T1
- [x] T2
- [x] T3
- [x] T4
- [x] T5
- [x] T6
- [x] T7
- [x] T8
- [x] T9
- [x] T10
- [x] T11
- [x] T12（76 项既有断言全通过：13+18+19+26）

顺序：T1 → T2（RED）→ T3 → T4 → T5 → T6 → T7（GREEN）→ T8 → T9 → T10 → T11 → T12。
