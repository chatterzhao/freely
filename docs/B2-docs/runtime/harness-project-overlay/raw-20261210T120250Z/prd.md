# PRD — --project 参与 ACP overlay 解析

## Goal

让 `harness-status` / `harness_config` 的 registry overlay 解析与 `--project` 语义一致：从任意 cwd 调用 `freely harness-status --project <root> --json`，项目级 `.freely/acp-tool-config.toml` 均生效，自定义 ACP tool（如 hwdevspace）三角色 `known=true`、`satisfied=true`。

## 实现方案

1. `docs/system/workspace/scripts/runtime/tool-registry-query.py`
   - `_find_project_root(registry_path, project=None)`：保留 `FREELY_PROJECT` 最高优先级；当未提供 env 且显式传入 project 时，返回该 project 的绝对路径；否则沿用 cwd 向上查找。
   - `_resolve_registry(registry_path, project=None)`：把 `project` 透传给 `_find_project_root`，用于 `<root>/.freely/acp-tool-config.toml` 覆盖层。
2. `docs/system/workspace/scripts/runtime/harness_status.py`
   - `load_registry(project=None)` 传入 `--project` 的值。
3. `docs/system/workspace/scripts/runtime/harness_config.py`
   - `_registry(project=None)` 传入 project；`validate()` / `apply()` 用已接收的 project 调用 `_registry`。
4. 新增 `docs/system/workspace/scripts/tests/test-harness-project-overlay.py`：
   - AT-001：`_find_project_root(registry, project=<tmp>)` 在不同 cwd 下返回 `<tmp>`。
   - AT-002：`_resolve_registry(registry, project=<tmp>)` 合并 `<tmp>/.freely/acp-tool-config.toml` 中的 tool。
   - AT-003：CLI 端到端：`cwd=/tmp`、`--project=<tmp>`，三角色 known/satisfied 为 true。

## 边界 / 非目标

- 不改角色能力判定 `REQUIREMENTS`，不改既有 tool 注册。
- 不移除 `FREELY_PROJECT` 语义；未传 project 时行为不变。
- 不启动真实 ACP 会话。

## Dev-Loop Handoff

- 实现文件：上述三个 runtime 脚本。
- 测试文件：`docs/system/workspace/scripts/tests/test-harness-project-overlay.py`。
- 验收：`python3 docs/system/workspace/scripts/tests/test-harness-project-overlay.py -v` 全绿；`harness-status --project <root> --json` 从项目外调用三角色 satisfied。
