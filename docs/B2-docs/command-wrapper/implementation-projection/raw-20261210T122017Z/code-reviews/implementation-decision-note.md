---
issue_id: I-20261210T122017Z-A
issue_path: docs/B2-docs/command-wrapper/implementation-projection/raw-20261210T122017Z/issues/I-20261210T122017Z-A.md
phase_state: in_dev
---

- issue_id: I-20261210T122017Z-A
- issue_path: docs/B2-docs/command-wrapper/implementation-projection/raw-20261210T122017Z/issues/I-20261210T122017Z-A.md

## Implementation Decision Note

- decision: 在 `bin/freely` thin 分发块新增 `issue-index` 分支（转发到 `bin/issue-index`）；`bin/issue-index` 的 exec 行补 `--project "$ROOT_DIR"`；新增 `test-issue-index-dispatch.py`。
- why_this: `bin/freely` 头注释明确规定 thin 命令在此分发、runtime 巨石保持行预算；`issue-adopt` 等同类命令已用此模式。`bin/freely` 与 `bin/issue-index` 是入口接线权威，底层 lifecycle 脚本已接受 `--project`，缺陷仅在入口，修两行 + 加测试即可，零 runtime 行为变更。
- alternatives_considered: (1) 在 runtime `main()` case 分发表加分支 —— 膨胀 ~20K 行巨石，违反 thin 分发设计，否决；(2) 在 AGENTS.md 删除 `freely issue-index` 声明 —— dogfood 确实需要 issue 索引能力，删声明等于砍功能，否决。
- boundary_non_goals: 不改 lifecycle 索引逻辑；不在 runtime 巨石加分派；不顺带修 `governance-merge-gate` 等其它无路由 bin 脚本（按独立 raw issue 分治）；不改 AGENTS.md。
- residual_risk: 同类无路由 bin 脚本仍有系统性 drift（governance-*、merge-guarded、gitee-issue 等），本轮仅修 AGENTS 明确声明的 `issue-index`，扩大化重构留给独立 raw issue，避免 scope creep。
