# Tasks: ACP 工具配置 git-untracked 化（custom-tool-registry.toml）

- issue_id: I-20261205T071215Z-A

## T1 — tool-registry-query.py 合并项目 custom
- 在 `_resolve_registry` 中，读取项目根 `custom-tool-registry.toml`（存在则 `_merge_registries` 合并，custom 覆盖 system/home）。
- 路径解析：项目根 = registry 文件上溯或 `FREELY_PROJECT`/config；与 `~/.freely` 合并顺序 system < home < custom。

## T2 — 新增 tool-registry.toml.example
- `docs/system/workspace/tools/tool-registry.toml.example`：复制当前系统支持的 `[claude]/[codex]/[opencode]/[cline]` + 顶部注释说明"这是参考模板；自定义请新建项目根 custom-tool-registry.toml，不要改本文件"。

## T3 — freely init 生成空 custom + .gitignore
- `freely init`：项目根无 `custom-tool-registry.toml` 时生成（仅注释/空）；不覆盖已存在。
- `.gitignore` 增加 `custom-tool-registry.toml`。

## T4 — 校验器经合并 registry
- 确认 `bin/harness-status`（及 doctor/harness-select）经 `tool-registry-query.py` 读 registry；若直接读系统文件，改为走 query，使 custom 合并生效。

## T5 — AT 测试
- `docs/system/workspace/scripts/tests/test-custom-tool-registry.py`：AT-001 覆盖 FR-1..FR-4 + 基线红。
- 纳入 `bin/test-all` 的 CORE 列表；`projection.lock` 若需重录则重录。

## 完成定义
- AT-001 GREEN；基线 RED；bin/test-all --ci 全绿；develop tracked `tool-registry.toml` 零改动。