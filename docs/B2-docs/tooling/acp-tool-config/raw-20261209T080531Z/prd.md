# PRD: harness 校验器读组装 effective registry（消除「校验器≠运行时」）

- issue_id: I-20261209T080531Z-A
- source_raw: raw-20261209T080531Z
- workflow_kind: fix
- milestone: M-20261209T080531Z-A
- epic: tooling
- story: acp-tool-config（复用；本 issue 是 PR1 `I-20261205T071215Z-A` 显式推迟的 PR2 校验器对齐部分）

## Goal

让 `bin/harness-status` 与 `bin/harness-select validate|apply` 读到**与运行时同一份** effective registry，使用户在 `acp-tool-config.toml` overlay 中新增的自定义 ACP 工具在校验器侧与系统内置工具同等可见——不再报 `unknown tool` / `tool has no ACP adapter`，`apply` 不再恒 `applied: false`，`--strict` 不再恒失败。

无 overlay 时输出与改动前逐字节一致（零回归）。

## 实现方案

### 契约（沿用 PR1，不改）

运行时经 `tool-registry-query.py::_resolve_registry` 读取有效 registry，4 层（后者覆盖前者、按 `[tool]` **整块**）：

1. `docs/system/workspace/tools/tool-registry.toml`（tracked 真源）
2. `~/.freely/tool-registry.toml`（legacy home 覆盖）
3. `~/.freely/acp-tool-config.toml`（home 用户配置）
4. `<root>/.freely/acp-tool-config.toml`（项目用户配置，最高）

`<root>` 解析：`FREELY_PROJECT` > cwd 向上找含 `.freely/` 的祖先 > cwd。

### 修改 1: `harness_status.py` — `load_registry()` 改读 effective registry

`load_registry()`（第 40-41 行）是该模块**唯一**的 registry 装配点（下游 `infer_tool` / `registry_tool` / `capabilities_for` / `resolve_binary` / `enrich_role` 全部只消费传入 dict）。

改后：以 `importlib.util.spec_from_file_location` 加载 `tool-registry-query.py`，调用 `_resolve_registry(str(REGISTRY_PATH))`；模块缺失 / 系统 registry 缺失或损坏时回落 `{}`（保持 `main()` 第 302-304 行「`tool registry missing` + return 2」的既有行为）。

### 修改 2: `harness_config.py` — `_registry()` 改读 effective registry

`_registry()`（第 30-31 行）是该模块**唯一**的 registry 装配点（`validate()` 的 `_tool` / `_capabilities` / `_health` 全部只消费其返回）。

改后：同一手法；异常回落 `{}`（保持既有「unknown tool」判定）。

### 修改 3: 新增 AT `docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py`

端到端驱动真实 CLI（`bin/harness-status` / `bin/harness-select`），隔离 `HOME` / `USERPROFILE` + 显式 `FREELY_PROJECT`，覆盖：自定义工可见、`validate` 通过、`apply` 落盘、`--strict` 不失败、无 overlay 零回归、坏 overlay 不崩、`tool-registry-query.py` 缺失回落。

## 不退化边界

- **`tool-registry-query.py` 零改动**：不改 `_merge_registries` 整块覆盖语义、不改 4 层优先级、不改 CLI 契约、不加参数。
- 不改 tracked `docs/system/workspace/tools/tool-registry.toml`。
- `REGISTRY_PATH` 常量保留（仍是 4 层中的第一层与 fallback），既有引用不破。
- 坏 overlay（非法 TOML）静默跳过、不崩（由 `_overlay` 天然保证，校验器侧只需兜住系统 registry 异常）。
- 无 overlay 时 registry 与改动前完全相同。
- 校验器**不**新增「overlay 来源诊断」输出，保持输出契约不变。

## 明确不在本 issue

- `freely init` 的 overlay 工具发现（另开 `raw-20261209T080840Z`）
- `freely acp-tool sync|reset`（PR2 其他部分）
- `acp.args` 列表序列化逗号拼接（另开 `raw-20261209T080618Z`）
- slot 命名正则（另开 `raw-20261209T080757Z`）
- registry 死配置 `permission.mechanism` / `bridge_socket_suffix`（另开 `raw-20261209T080723Z`）
- fork 能力硬编码（另开 `raw-20261209T080904Z`）
- usage 字段名硬编码（另开 `raw-20261209T080930Z`）
- `--project` 作用域化 overlay（需同时改运行时与校验器，本 issue 不做，见 brainstorm §3 A5）

## 功能需求

- FR-1：overlay 中定义的自定义工具在 `bin/harness-status` 中 `known=true`、`capabilities` 来自 overlay 声明、不再产生 `unknown adapter` warning。
- FR-2：`bin/harness-select validate` 对自定义 slot 返回 `ok: true`，无 `unknown tool` / `tool has no ACP adapter` error。
- FR-3：`bin/harness-select apply` 对自定义 slot `applied: true`，写入 agent-table 并留审计。
- FR-4：`bin/harness-status --strict` 对自定义工具 exit 0。
- FR-5：无 overlay 时行为与改动前完全一致（既有 4 个 harness 测试文件全绿）。
- FR-6：坏 overlay 静默跳过；`tool-registry-query.py` 缺失时回落直读系统 registry，均不崩溃。
- FR-7：基线（develop）在 FR-1..FR-4 上红。

## 验收

见 `verification/pre-tests.md`。

## Dev-Loop Handoff

- 修改文件: `harness_status.py`（1 处装配点 + loader）、`harness_config.py`（1 处装配点 + loader）、新增 1 个 AT 文件
- 改动: ~60 行（含新增测试）
- 不触碰: `tool-registry-query.py`、`tool-registry.toml`、既有 4 个 harness 测试文件
