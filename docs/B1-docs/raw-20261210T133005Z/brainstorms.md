# Brainstorms — raw-20261210T133005Z

> 结论：**继续**，单一 candidate `C-20261210T133005Z-A`

## 0. 设计意图审计

### 0.0 关键词广搜与交叉

| 关键词族 | 主要命中 |
|---|---|
| `FREELY_ACP_*_BIN` schema | `contracts/config/schema.yaml`（仅 4 个内置键：CLAUDE/CLINE/CODEX/OPENCODE） |
| 动态键派生 | `docs/system/workspace/scripts/runtime/freely:14755,21514` — `_config_key="FREELY_ACP_$(echo "$base_tool" | tr '[:lower:]' '[:upper:]')_BIN"` |
| 校验逻辑 | `docs/system/workspace/scripts/quality/config_schema.py:108-116` — 未知顶层键一律 `unknown key` |
| doctor 接线 | `docs/system/workspace/scripts/runtime/freely` `cmd_doctor` 调用 `config_schema.py` |
| overlay 工具发现 | `docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z`（已 completed）—— init 用 `--list` 发现 registry 中的自定义工具并写缓存键 |

三类分层：

| 分层 | 文件 | 判定 |
|---|---|---|
| 权威运行时行为 | `runtime/freely:14755,21514` 动态派生任意工具键 | 设计：任意 ACP 工具（含 overlay）都应能缓存 bin 路径 |
| 权威写入方 | init 流程写 `FREELY_ACP_<TOOL>_BIN`（raw-20261209T080840Z 已修 --list 发现） | 合法键来源 |
| 缺陷 | `config_schema.py` 静态白名单 + `schema.yaml` 仅 4 键 | 自定义工具键被误判 unknown |

矛盾：init 与 runtime 均支持任意工具的 `FREELY_ACP_<TOOL>_BIN`，但 `freely doctor` 的 schema 校验只认 4 个内置工具，导致用 overlay 自定义 ACP 工具（本机 hwcloud）的项目永远 `config_schema: INVALID`。

平台镜像：GitHub #5342 / Gitee IL1Z8E，均 OPEN，标题一致，无其它 open issue 覆盖「schema 拒绝动态 ACP bin 键」。

### 0.1 四行实质结论

1. **外部锚点**：`freely doctor` 实测输出 `unknown key 'FREELY_ACP_HWCLOUD_BIN' (no schema entry)`；runtime 明确按工具名动态派生该键。
2. **判定**：**bug（校验层与运行时契约漂移）**——运行时契约「任意工具 bin 键合法」正确，schema 静态白名单过窄。
3. **冲突**：无。CONSTITUTION/LAWS 不要求只支持 4 个内置工具；放宽模式不放宽未知键，不破坏 fail-closed。
4. **影响面**：仅 `config_schema.py` 的未知键检查；不改 schema.yaml 键数（避免破坏 `test-config-schema-validation.py` 的 58 键断言）、不改运行时键派生。

### 0.2 全局适配四问

- **Q1 类别**：校验层契约对齐 bug。
- **Q2 职责边界**：`config_schema.py` 拥有「哪些顶层键合法」的判定；schema.yaml 是静态声明源；运行时是键的派生源。三者需对「动态键模式」达成一致。
- **Q3 结构性冲突**：加键到 schema.yaml 会让 `S4 schema covers all 58 config keys` 失败（当前 61 键已是既有失败），故采用模式校验而非加键。
- **Q4 门禁失配**：`freely doctor` 的 doc gate 因该误报失败；修后 doctor 在自定义 ACP 工具项目上应通过。

### 0.3 二元决策

**继续（Decision: proceed）**。修法：在 `config_schema.py` 的未知键检查中，对匹配 `^FREELY_ACP_[A-Z0-9_]+_BIN$` 的键按模式接受并做 str 类型校验，其余未知键继续 fail-closed。

证据：平台镜像 https://github.com/chatterzhao/freely/issues/5342 与 https://gitee.com/zhaoquan/freely/issues/IL1Z8E 原文一致；锚点 `runtime/freely:14755,21514` 动态派生键为可证伪断言——若运行时不按工具名派生，则本 issue 不成立；实测 `freely doctor` 报 `unknown key 'FREELY_ACP_HWCLOUD_BIN'` 证伪了「schema 已覆盖合法键」的假设。后继 URL/原文引用与证伪结论均已固化。

## 1. 决策（发散 → 收敛）

- **方案 A（采用）**：模式校验——`DYNAMIC_ACP_BIN_KEY = re.compile(r"^FREELY_ACP_[A-Z0-9_]+_BIN$")`，命中则校验 str 类型后跳过 unknown-key 判定。
- **方案 B（否决）**：把 `FREELY_ACP_HWCLOUD_BIN` 加进 schema.yaml——只能修一个工具，其它自定义工具仍失败，且改动 schema 键数影响既有测试。
- **方案 C（否决）**：关闭 schema 校验——破坏 fail-closed，不可接受。

## 2. 验收方向

见 `candidates.md` 与 B2 `verification/pre-tests.md`。
