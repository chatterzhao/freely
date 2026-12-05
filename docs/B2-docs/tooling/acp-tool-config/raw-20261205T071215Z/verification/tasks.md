# Tasks: ACP 工具配置 git-untracked 化（acp-tool-config.toml 分层覆盖）

- issue_id: I-20261205T071215Z-A

## T1 — tool-registry-query.py 分层合并（核心）
- 新增 `_find_project_root()`：`FREELY_PROJECT` > cwd 向上找 `.freely/` > cwd。
- 新增 `_overlay(data, path)`：存在则 `_merge_registries` 合并，坏文件静默跳过。
- `_resolve_registry()` 按序合并：系统 `tool-registry.toml` → `~/.freely/tool-registry.toml`(legacy) → `~/.freely/acp-tool-config.toml`(home) → `<root>/.freely/acp-tool-config.toml`(项目)。

## T2 — tracked 参考模板
- `docs/system/workspace/tools/tool-registry.toml.example`：含 `[claude]/[codex]/[opencode]/[cline]` + 顶部说明"这是参考模板；自定义请用 `.freely/acp-tool-config.toml` 或 `~/.freely/acp-tool-config.toml`（git 不跟踪、整块覆盖、项目优先），不要改本文件"。

## T3 — gitignore
- 确认 `.freely/` 已被忽略（用户配置天然不跟踪）。
- 移除过期的 `custom-tool-registry.toml` 行。

## T4 — AT-001 测试 + CI 登记
- `docs/system/workspace/scripts/tests/test-acp-tool-config.py`：TC1–TC9 覆盖 FR-1..FR-5 + 基线红；用隔离的临时 HOME/FREELY_PROJECT，绝不读写真实 `~/.freely`。
- 登记进 `bin/test-all` 的 CORE + CI_CORE。

## 完成定义
- AT-001 GREEN `11 ok / 0 failed`；基线（develop 版 query.py）RED `6 failed`。
- `bin/test-all --ci` 含本测试且全绿。
- develop tracked `tool-registry.toml` 零改动。

## 不在本 PR（PR2 跟进）
- `freely init` 渲染、`sync/reset/baseline/.bak`、升级自动 sync、`diff`。
- `harness_status.py`/`harness_config.py` 对齐到合并读取（当前"校验器≠运行时"缺口）。