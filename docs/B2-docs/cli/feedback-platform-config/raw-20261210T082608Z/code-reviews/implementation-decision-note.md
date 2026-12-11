---
issue_id: I-20261210T082608Z-A
issue_path: docs/B2-docs/cli/feedback-platform-config/raw-20261210T082608Z/issues/I-20261210T082608Z-A.md
phase_state: completed
---

# Implementation Decision Note: I-20261210T082608Z-A

- issue_id: I-20261210T082608Z-A
- issue_path: docs/B2-docs/cli/feedback-platform-config/raw-20261210T082608Z/issues/I-20261210T082608Z-A.md
- verdict: pass

## Implementation Decision Note

- decision: cmd_feedback 的 source_config 与 freely_config.py --project 均改为 resolve_project_or_fail "" 1 的结果（项目根），不再用 $SELF_ROOT。
- why_this: 自举时 SELF_ROOT==项目根故正确；安装态 SELF_ROOT 指向 ~/.freely/versions/<ver>，无 config.toml，外部项目 feedback 必然报 'no platforms configured'。
- alternatives_considered: 在 SELF_ROOT 下复制 config.toml（第二真源，错误）；要求用户 cd 到 freely 安装目录（违背 feedback 入口定义）。
- boundary_non_goals: 不改 feedback edit 的平台 discovery 回落；不改 platform-adapter 角色解析；不改参数解析；净增 0 行（runtime 已超预算）。
- residual_risk: resolve_project_or_fail 在既无 git 又无 config 的目录下返回 PWD；由 allow_uninitialized=1 兜底，符合 feedback 可用场景。
