# Candidates

## C-20261211T072539Z-A: 迁移后 pr-review 身份解析 fallback 到项目根

- candidate_format_version: v2
- title: FREELY_HOME 路径失效时，reviewer/manager 身份解析回退到 PROJECT_ROOT 的 agent-table
- status: promoted
- decision_reason: dogfood 实测迁移路径的 worktree 中 pr-review-guarded 因 FREELY_HOME 指向旧绝对路径、且 wt-create 只 link 未 copy agent-table.toml，导致 manager 身份 fail-closed；bootstrap_contract 禁止 copy（single-source-of-truth），故只能在解析侧 fallback。
- next_action: 修改 owner_lane._home 与 pr-review-guarded 的 FREELY_HOME 解析 → 新增 RED 测试 → dev 实现 → GREEN → pr-create → pr-review → pr-merge
- revisit_trigger: N/A（已 promote）
- design_verdict: 实现未完成（解析侧未对失效 FREELY_HOME 做 fallback）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/owner_lane.py:49
  - docs/system/workspace/scripts/runtime/owner_lane.py:56
  - docs/system/workspace/scripts/worktree/pr-review-guarded:380
  - docs/system/workspace/scripts/worktree/pr-review-guarded:384
  - docs/system/workspace/scripts/runtime/bootstrap_contract.py:43
  - .freely/config.toml:4
  - https://github.com/chatterzhao/freely/issues/5387
  - https://gitee.com/zhaoquan/freely/issues/IL250I
- acceptance_criteria:
  - owner_lane._home 在 FREELY_HOME 路径不含有效 agent-table.toml 时 fallback 返回 project
  - pr-review-guarded 在 FREELY_HOME 查 manager 失败时 fallback 到 PROJECT_ROOT 的 agent-table
  - 不复制 agent-table.toml 到 worktree（遵守 single-source-of-truth）
  - FREELY_HOME 有效时行为不变（仍从 owner home 解析）
  - 迁移场景下 pr-review-guarded 身份解析出 manager，不再 fail-closed
  - 新增测试在基线报 RED、修复后 GREEN
- promotion_gate: B1 判定继续；不触碰 init 写入语义（IL1WM9 承接）与 wt-adopt-pr ROOT_DIR（IL1W66 承接）
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: single-agent
  - summary: 交叉验证 owner_lane/pr-review-guarded/bootstrap_contract 三处真源，确认 copy 方案违反约束、fallback 方案最小且边界清晰
  - verdict: pass
- promoted_issue_id: I-20261211T072539Z-A
- promoted_issue_path: docs/B2-docs/agent-orchestration/reviewer-identity/raw-20261211T072539Z/issues/I-20261211T072539Z-A.md
- milestone: M-20261211T072539Z-A
- session_refs: []
