# Implementation Decision Note: I-20261210T082727Z-A

## Decision
- 在 `ensure-acp-binary` 中 source `paths.sh`，用 `freely_tool_registry_path` / `freely_tool_registry_query_path` 解析 registry 与 query 路径，root 由脚本所在目录向上推导。
- 调用方 `freely` 捕获 ensure_script 的 stderr 并写入 WARN 日志，不再 `2>/dev/null` 静默丢弃。
- `case` 增加 MINGW/MSYS/CYGWIN 分支，映射 `x86_64-pc-windows-gnu`（aarch64 对应 `aarch64-pc-windows-gnu`）。

## Alternatives rejected
- 在 runtime 目录复制 tool-registry.toml：制造第二真源，#4154 已禁止。
- 仅文档说明手工配置 FREELY_ACP_*_BIN：不修根因。

## Rationale
路径 accessor 是 #4154 确立的唯一真源；主程序已对齐，本脚本漏改属实现残留。错误透传让 dogfood/用户能定位根因。Windows triplet 是跨平台契约要求。

## Boundary / non-goals
- 不改 ACP SDK 安装逻辑；不改缓存目录布局；不在本 issue 实装 hwcloud/opencode adapter。

## Residual risk
- root 推导依赖脚本固定位于 `<root>/docs/system/workspace/scripts/runtime/`；目录迁移需同步。测试已断言该路径关系。
