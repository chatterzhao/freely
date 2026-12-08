---
issue_id: I-20261205T071215Z-A
issue_path: docs/B2-docs/tooling/acp-tool-config/raw-20261205T071215Z/issues/I-20261205T071215Z-A.md
phase_state: completed
---

- issue_id: I-20261205T071215Z-A
- issue_path: docs/B2-docs/tooling/acp-tool-config/raw-20261205T071215Z/issues/I-20261205T071215Z-A.md

# Implementation Decision Note

- decision: 在 `tool-registry-query.py` 的 `_resolve_registry` 增加分层 overlay 合并（系统 `tool-registry.toml` < `~/.freely/tool-registry.toml` legacy < `~/.freely/acp-tool-config.toml` < `<root>/.freely/acp-tool-config.toml`），沿用既有 `_merge_registries` 的整块 `[tool]` 覆盖（用户为准）语义；新增 `_find_project_root`（`FREELY_PROJECT` > cwd 祖先含 `.freely/` > cwd）与 `_overlay`（坏文件静默跳过、不崩）。
- why_this: 用户诉求是"不改 tracked `tool-registry.toml`、不靠发版，就能用 git-untracked 的项目本地文件自助加自定义 ACP"。真正启动 ACP 的运行时链（`start-lead-agent.sh` / `tool-launchers.sh` / `ensure-acp-binary` / `freely`）**全部经 `tool-registry-query.py`**，改这一处即可覆盖真实运行路径，改动面最小。
- alternatives_considered:
  - 直接改 tracked `tool-registry.toml` —— 违反 develop 纪律，用户无法自助，且版本升级会冲突；不采用。
  - 只保留 home-global `~/.freely/tool-registry.toml` 覆盖 —— 已有但不支持项目级作用域、校验器不认；不采用。
  - 深合并（逐字段 merge）—— 会让用户无法整块替换一个 tool 的定义，且与既有 `_merge_registries` 的"整块覆盖"语义冲突；不采用。
- boundary_non_goals: 不改 tracked `tool-registry.toml` 内容；不改 `_merge_registries` 既有语义；本 PR 不实现 `freely init` 渲染 / `sync` / `reset` / baseline / `.bak`（归 PR2）；不改 `harness_status.py` / `harness_config.py`（它们**直接读** `tool-registry.toml`、当前仍存在"校验器≠运行时"缺口——显式记录、PR2 对齐），不谎称已修。
- residual_risk: 校验器（harness-status / doctor / harness-select）未走合并读取，自定义 ACP 在运行时可用、但校验状态可能仍显示 unknown；PR2 统一到 assembled effective config。`_find_project_root` 依赖 `FREELY_PROJECT` 或 cwd 祖先 `.freely/`，从任意无关目录运行时找不到项目 overlay（预期行为，回退到系统集）。