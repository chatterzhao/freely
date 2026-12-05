# PRD: ACP 工具配置 git-untracked 化（acp-tool-config.toml 分层覆盖）

- issue_id: I-20261205T071215Z-A
- source_raw: raw-20261205T071215Z
- workflow_kind: feature
- milestone: M-20261205T071215Z-A
- story: tooling/acp-tool-config（新建 story）

## 目标

让用户能**不改 tracked 文件、不等发版**，就用项目本地 git-untracked 的 `acp-tool-config.toml` 自助接入自定义 ACP。本 PR 只做**运行时读取链路**这一块；`init` 渲染与 `sync/reset` 迁移归 PR2。

## 文件分层与优先级（本 PR 的契约）

运行时经 `tool-registry-query.py` 读取有效 registry，分层（后者覆盖前者、按 `[tool]` **整块**、同名以高优先级为准）：

1. `docs/system/workspace/tools/tool-registry.toml`（**tracked，真源**，不动）
2. `~/.freely/tool-registry.toml`（legacy home 覆盖，**保留兼容**）
3. `~/.freely/acp-tool-config.toml`（**home 用户配置**，git 不跟踪）
4. `<root>/.freely/acp-tool-config.toml`（**项目用户配置，最高**，git 不跟踪）

> `<root>` 解析：`FREELY_PROJECT` 环境变量 > cwd 向上找含 `.freely/` 的祖先 > cwd。

## 唯一改动范围（本 PR）

1. `docs/system/workspace/scripts/runtime/tool-registry-query.py`：新增 `_find_project_root` / `_overlay`，`_resolve_registry` 按上面 4 层顺序合并；沿用 `_merge_registries` 的整块覆盖语义。
2. 新增 tracked 参考模板 `docs/system/workspace/tools/tool-registry.toml.example`（含 `[claude]/[codex]/[opencode]/[cline]` + 用法说明）。
3. `.gitignore`：`.freely/` 已在忽略列表（用户配置天然不跟踪）；移除过期的 `custom-tool-registry.toml` 行。
4. 新增 AT `docs/system/workspace/scripts/tests/test-acp-tool-config.py`，并登记进 `bin/test-all` CORE + CI_CORE。

## 明确不在本 PR（PR2）

- `freely init` 自动从 example 渲染 `acp-tool-config.toml`（不碰已知有 bug 的 `freely init` #IL0376）。
- `freely acp-tool sync|reset`、baseline 三方合并、`.bak`、升级自动 sync、`diff`。
- **校验器对齐**：`harness_status.py` / `harness_config.py` 目前**直接读** `tool-registry.toml`，未走 query，故仍存在"校验器≠运行时"。本 PR **不**改它们（避免扩大改动面、牵动既有 harness 测试），在 PR2 统一对齐。这是已知、显式记录的缺口，不谎称已修。

## 不退化边界

- 不改 `tool-registry.toml` 现有内容；不改 `_merge_registries` 整块覆盖语义。
- legacy `~/.freely/tool-registry.toml` 继续生效（TC5 守卫）。
- 无任何 overlay 时结果与现状完全一致（TC7 守卫）。
- 坏 overlay（非法 TOML）静默跳过、不崩（TC6 守卫）。

## 功能需求

- FR-1：项目 `<root>/.freely/acp-tool-config.toml` 存在时，其 `[tool]` 块整块覆盖系统/home 同名块；不存在时行为不变。
- FR-2：home `~/.freely/acp-tool-config.toml` 同语义，优先级低于项目。
- FR-3：legacy `~/.freely/tool-registry.toml` 仍合并（兼容）。
- FR-4：坏 overlay 降级、无 overlay 不回归。
- FR-5：`tool-registry.toml.example` 存在；`.freely/` 被 gitignore（用户配置不跟踪）。
- FR-6：基线（develop）在 FR-1..FR-3 上红。

## 验收

见 `verification/pre-tests.md`（AT-001 GREEN 11/11；基线 RED 6 failed）。