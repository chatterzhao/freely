---
candidate_id: C-20261210T123321Z-A
status: promoted
source_raw: raw-20261210T123321Z
created_at: 2026-12-11
milestone: M-20261210T123321Z-A
---

## C-20261210T123321Z-A: feedback 出站写遵循平台能力角色

- candidate_format_version: v2
- milestone: M-20261210T123321Z-A
- promoted_issue_id: I-20261210T123321Z-A
- promoted_issue_path: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/issues/I-20261210T123321Z-A.md
- title: 在 freely feedback 创建路径 source_config，使 platform-adapter 按 primary/intake 角色分派
- status: promoted
- design_verdict: 设计完整（可验证切片，端到端可测）
- anchor_refs: `runtime/freely:25267 cmd_feedback`（create 分支无 source_config）；`runtime/freely:4467 source_config`；`sync/platform-adapter.py:1461 _issue_write_targets`；`sync/platform_roles.py:47 resolve_roles`
- decision_reason: 平台能力角色已在 Python adapter 落地，但 feedback 是唯一未把 config.toml export 给 adapter 的出站写路径，导致新 issue 双平台创建、raw replica 对账失败。修复在单一入口 source_config，legacy 语义不变。
- next_action: 进入 B2 物化 I-20261210T123321Z-A；RED→dev→GREEN。
- revisit_trigger: 若未来新增其他出站写命令，复用同一 source_config 约定，不另建通道。
- acceptance_criteria:
  - 配置 primary=gitee / intake=github 时，feedback 调用 adapter 子进程 env 含 `FREELY_PRIMARY_PLATFORM=gitee`、`FREELY_INTAKE_PLATFORMS=github`。
  - adapter 依据角色只向 primary 创建（intake 不创建新副本）。
  - 本地 raw metadata 的 primary_platform 取 FREELY_PRIMARY_PLATFORM，而非 configured 列表首项。
  - 未配置角色时，legacy 行为逐字节不变（两平台都创建）。
- promotion_gate: 全部 acceptance_criteria 可用隔离 fixture 对象化验证；legacy 回归不变；改动面收敛在 runtime/freely + 测试。
