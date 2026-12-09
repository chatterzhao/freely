# Tasks: harness 校验器读组装 effective registry

- issue_id: I-20261209T080531Z-A
- milestone: M-20261209T080531Z-A
- source_raw: raw-20261209T080531Z

## T-1 — RED：新增 AT 并确认基线红

- [x] T-1.1 新增 `docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py`，隔离 `HOME` / `USERPROFILE` + 显式 `FREELY_PROJECT`，覆盖 AT-001..AT-006
- [x] T-1.2 在未改动的基线上执行，确认 AT-001..AT-004 失败（RED 成立），AT-005/AT-006 作为回归护栏记录基线结果
- [x] T-1.3 把 RED 实际输出写回 `verification/pre-tests.md` 的 `actual_RED_output` 与 `red-green-status: red`

## T-2 — `harness_status.py` registry 装配点改读 effective registry

- [x] T-2.1 `load_registry()` 改为以 `importlib.util.spec_from_file_location` 加载 `tool-registry-query.py` 并调用 `_resolve_registry(str(REGISTRY_PATH))`
- [x] T-2.2 模块缺失 / 系统 registry 缺失或损坏时回落 `{}`，保持 `main()` 的 `tool registry missing` + `return 2` 行为
- [x] T-2.3 `REGISTRY_PATH` 常量保留（4 层中的第一层与 fallback），既有引用不破

## T-3 — `harness_config.py` registry 装配点改读 effective registry

- [x] T-3.1 `_registry()` 改为同一手法读 effective registry
- [x] T-3.2 异常回落 `{}`，保持既有 `unknown tool` 判定不变

## T-4 — 回归护栏

- [x] T-4.1 确认 `tool-registry-query.py` 零改动（`git diff` 为空）
- [x] T-4.2 确认 tracked `docs/system/workspace/tools/tool-registry.toml` 零改动
- [x] T-4.3 跑既有 `test-harness-status.py` / `test-harness-config.py` / `test-harness-role.py`，确认无新增失败

## T-5 — GREEN 与晋级证据

- [x] T-5.1 在 fix 工位跑全量 AT，确认 AT-001..AT-007 全绿，写回 `actual_output` / `red-green-status: green` / `status: pass`
- [x] T-5.2 把新增 AT 登记进 `bin/test-all` 的 `CORE` + `CI_CORE`
- [x] T-5.3 证据日志落 `verification/test-evidence/acceptance-*.log`（必要时 `git add -f`）
- [x] T-5.4 产出 `code-reviews/implementation-decision-note.md` 与 `code-reviews/pr-review-raw-20261209T080531Z.md`（含 `## Implementation Decision Note` 五字段）
- [x] T-5.5 在 test-pre-merge 工位绑定 HEAD 复跑，作为 `develop_merge` 晋级证据

## 完成定义

- AT-001..AT-007 全绿；基线（develop）在 AT-001..AT-004 上红。
- `tool-registry-query.py` 与 tracked `tool-registry.toml` 零改动。
- 无 overlay 时校验器输出与改动前完全一致。

## 不在本 issue

- `freely init` 的 overlay 工具发现（`raw-20261209T080840Z`）
- `acp.args` 列表序列化逗号拼接（`raw-20261209T080618Z`）
- slot 命名正则（`raw-20261209T080757Z`）
- registry 死配置 `permission.mechanism` / `bridge_socket_suffix`（`raw-20261209T080723Z`）
- fork 能力硬编码（`raw-20261209T080904Z`）
- usage 字段名硬编码（`raw-20261209T080930Z`）
- `--project` 作用域化 overlay（需同时改运行时与校验器）
