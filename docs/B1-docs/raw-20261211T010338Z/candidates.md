# Candidates

## C-20261211T010338Z-A: config.toml → env 角色桥接

- candidate_format_version: v2
- title: guarded 生命周期命令统一加载 config 角色
- status: promoted
- decision_reason: resolve_roles 只读 env，config.toml 角色不生效，导致向 intake 推代码。
- next_action: B2 物化 I-* → RED → 实现 → GREEN → PR 生命周期
- revisit_trigger: 若角色配置真源改为 env-only，需重审。
- acceptance_criteria:
  - read_config_roles 从 config.toml 读取角色键
  - resolve_roles(project=...) 从 config 回退且 env 优先
  - freely_export_platform_roles 导出角色变量
  - 四个 guarded 入口调用桥接函数
  - 无配置时 legacy 行为不变
- promotion_gate: B1 判定继续；根因实证；无覆盖者。
- design_verdict: bug（配置/执行分裂）
- anchor_refs:
  - docs/system/workspace/scripts/sync/platform_roles.py
  - docs/system/workspace/scripts/runtime/platform-roles.sh
  - docs/system/workspace/scripts/runtime/freely
  - https://github.com/chatterzhao/freely/issues/5370
- promoted_issue_id: I-20261211T010338Z-A
- promoted_issue_path: docs/B2-docs/platform/platform-roles-config-bridge/raw-20261211T010338Z/issues/I-20261211T010338Z-A.md
- milestone: M-20261211T010338Z-A
- session_refs: []
