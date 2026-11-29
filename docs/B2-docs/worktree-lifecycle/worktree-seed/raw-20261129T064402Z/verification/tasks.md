# Tasks: I-20261129T064402Z-A

owner issue: `I-20261129T064402Z-A`
pre-tests: `docs/B2-docs/worktree-lifecycle/worktree-seed/raw-20261129T064402Z/verification/pre-tests.md`

| # | 任务 | 覆盖 AT | 交付物 |
|---|---|---|---|
| T1 | 新增 `docs/system/workspace/scripts/lifecycle/dropped_lane.py`（常量 + `read_phase_state` + `classify`） | AT-001 | 模块 |
| T2 | `phase_gate.py` 改为消费并重新导出 `dropped_lane` | AT-001 / AT-004 | 模块改造 |
| T3 | `raw-reconciliation-gate.py` 新增 `--dropped-docs-only` + receipt `lane` 字段 | AT-002 | 模块改造 |
| T4 | `worktree-common.sh` 新增 `freely_wt_raw_closeout_lane`，并在对账函数注入 flag | AT-003 | 模块改造 |
| T5 | `pr-create-guarded` Step 0c / 2c2 / 2d 的 lane 分支 | AT-005（人工） | 命令改造 |
| T6 | `pr-review-guarded` lane 分支（跳过 I-*，review 落 B1-docs） | AT-005（人工） | 命令改造 |
| T7 | `pr-merge-guarded:733` verdict 查找覆盖 `docs/B1-docs` | AT-005（人工） | 命令改造 |
| T8 | `wt-close` 相位放行 dropped + lane 跳过测试工位 | AT-005（人工） | 命令改造 |
| T9 | 新增 `tests/test-dropped-lane.py`（AT-001/002） | AT-001 / AT-002 | 测试 |
| T10 | 新增 `tests/unit/t-dropped-lane-01.sh`（AT-003） | AT-003 | 测试 |
| T11 | 扩展 `tests/unit/t-phase-gate-01.sh`（AT-004） | AT-004 | 测试 |
| T12 | 新增 `tests/run-dropped-lane-e2e.sh`（AT-005 脚本化取证） | AT-005 | 测试 |
| T13 | 在 test-pre-merge 工位跑全量 GREEN，写 test-evidence | AT-001..005 | 证据 |

顺序：T9/T10/T11/T12（RED）→ T1 → T2 → T3 → T4 → T5..T8 → 复跑（GREEN）→ T13。
