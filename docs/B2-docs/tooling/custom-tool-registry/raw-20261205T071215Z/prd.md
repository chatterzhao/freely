# PRD: ACP 工具配置 git-untracked 化（custom-tool-registry.toml）

- issue_id: I-20261205T071215Z-A
- source_raw: raw-20261205T071215Z
- workflow_kind: feature
- milestone: M-20261205T071215Z-A
- story: tooling/custom-tool-registry（新建 story）

## 目标

把 ACP 工具配置从"必须改 tracked `tool-registry.toml` 或等发版"改成"项目本地 git-untracked `custom-tool-registry.toml` 自助配置 + 系统 `tool-registry.toml.example` 参考 + 自动组装"，并让校验器与运行时读同一份组装结果。**方案 A（避免 stale-override）**：`custom-tool-registry.toml` 默认留空，系统默认永远来自 tracked `tool-registry.toml`。

## 唯一改动范围

1. `docs/system/workspace/scripts/runtime/tool-registry-query.py`：`_resolve_registry` 增加合并**项目本地** `custom-tool-registry.toml`（项目根，git-untracked）。合并顺序 `system < ~/.freely(home) < 项目 custom`，沿用 `_merge_registries` 的"整块覆盖、custom 为准"。
2. 新增 `docs/system/workspace/tools/tool-registry.toml.example`（tracked，含当前支持的 `[claude]/[codex]/[opencode]/[cline]` + 如何自定义的注释）。
3. `freely init`：若项目根无 `custom-tool-registry.toml`，生成一个**空/仅注释**的（git-untracked）；不覆盖已有。`.gitignore` 加 `custom-tool-registry.toml`。
4. 校验器（`harness-status`/`harness-select`/`doctor`）：确认其经 `tool-registry-query.py` 读 registry；若未走，改为走 query，使 custom 合并对校验器也生效（消除"校验器≠运行时"）。

## 不退化边界

- 不放宽任何门禁；不改 `tool-registry.toml` 现有段内容；不改 `_merge_registries` 既有整块覆盖语义。
- home `~/.freely/tool-registry.toml` 兼容保留（优先级在项目 custom 之下）。

## 功能需求

- FR-1：项目根存在 `custom-tool-registry.toml` 时，其 `[tool]` 块整块覆盖 system/home 同名块；不存在时行为与现状完全一致。
- FR-2：`freely init` 生成空（含注释）`custom-tool-registry.toml`，不覆盖已有；`.gitignore` 忽略它。
- FR-3：`tool-registry.toml.example` tracked，可作参考；init **不**整份复制（避免 stale-override）。
- FR-4：至少 `harness-status` 经合并后的 registry 能识别 `custom-tool-registry.toml` 里的自定义 ACP tool。
- FR-5：基线（develop）在 FR-1..FR-4 上红（无 custom 合并、无 example、init 不生成、校验器不认自定义）。

## 验收

见 `verification/pre-tests.md`。