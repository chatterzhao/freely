---
b1_id: B1-20261210T120250Z
phase_state: completed
source_raw: raw-20261210T120250Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1YSA
produced_candidate: C-20261210T120250Z-A
created_at: 2026-12-10
---

# Brainstorms — raw-20261210T120250Z

> 结论：**继续**，单一 candidate `C-20261210T120250Z-A`（修复 `--project` 未参与 ACP overlay 解析）。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

关键词族表（搜 `docs/`、`bin/`、`.freely/`）：
- `--project` / `FREELY_PROJECT` → `docs/system/workspace/scripts/runtime/tool-registry-query.py:72`（`_resolve_registry` / `_find_project_root`）、`bin/harness-status`、`docs/system/workspace/scripts/runtime/harness_status.py:317`。
- `acp-tool-config.toml` / overlay → `tool-registry-query.py:75-92`（overlay 层：home config → project config）。
- `harness-status` / `REQUIREMENTS` → `harness_config.py:13`、`harness_status.py:80`（read_roles / infer_tool / enrich_role）。
- `hwdevspace` → `.freely/acp-tool-config.toml`（本机 overlay，binary=hwcloud）、`.freely/agent-table.toml`（三角色 slot=hwdevspace-apikey-hwdevspace）。

怀疑多份文档：是。一个工具的注册可能有多份来源（系统 registry、home overlay、project overlay），且 runtime 与 validator 是两条调用链，不能只读一份即下结论。

三类分层表：
- 当前生效实现：`tool-registry-query.py::_resolve_registry`（overlay 合并真源）、`harness_status.py::load_registry`（校验器入口）。
- 权威契约：`harness_config.py`（角色能力判定 `REQUIREMENTS`、`_tool`、`_capabilities`、`_health`）；CLI 约定 `--project` 应指向被校验项目。
- 当前环境事实：本机 `.freely/acp-tool-config.toml` 声明 `[hwdevspace]`，`hwcloud serve --acp` 可用，`harness-status` 从项目外调用误判。

矛盾清单：`harness_status.py` 接收 `--project`，但 `load_registry()→_resolve_registry()` 走的 `_find_project_root()` 只用 cwd/`FREELY_PROJECT`，不同 cwd 得到不同 registry → 同一项目两种结论；与「同一工具真源」契约冲突。

二元决策：**继续**。证据：gitee IL1YSA（https://gitee.com/zhaoquan/freely/issues/IL1YSA）；实测 `cd /tmp && harness-status --project <root>` 报 `unknown adapter 'hwdevspace'`，`cd <root>` 或 `FREELY_PROJECT=<root>` 则 satisfied=true。

平台 open issue 广搜：`platform-adapter.py search-all` 因 github CLI 未认证返回 unknown（记为 sync-debt，不当作无命中）；gitee IL1YSA 为唯一 owner claim，尚未被其他 issue 覆盖。

### 外部锚点（引用原文，至少两类）

- 权威契约：`harness_status.py` CLI 选项 `--project PROJECT  Project root (default: current directory)`，表明 project 是显式入参。
- 当前实现：`tool-registry-query.py`「`env = os.environ.get("FREELY_PROJECT", "")` … `cwd = os.getcwd()`」——`_find_project_root` 没有 project 参数。
- 既有表现状：`cd /tmp && freely harness-status --project <root> --json` → `"known": false, "warnings": ["unknown adapter 'hwdevspace'"]`；`cd <root>` → `"known": true, "satisfied": true`。
- 角色契约：`harness_config.py`「`REQUIREMENTS = {"manager": ["resume","tools","skills"], "worker": ["session_new","tools","skills"], "reviewer": ["resume","tools","skills"]}`」。

### 判定（五选一）

- **实现偏差**：validator 接收 project 参数却未把它传递给 overlay 解析，与 runtime 的「project 级 overlay 生效」语义不一致。不是设计错误（契约明确 `--project`），不是能力缺失（tool 本身已能解析）。

### 与既有断言的冲突

- 无。让 project 参与 overlay 解析不削弱任何既有 gate；`FREELY_PROJECT` 优先级保持不变，未传 project 时行为保持原样（向后兼容）。

### 影响面

- `tool-registry-query.py::_resolve_registry` / `_find_project_root`（增加可选 project 参数）。
- `harness_status.py::load_registry`（传入 `--project`）、`harness_config.py::_registry`（传入 project，使 `validate/apply` 一致）。
- 新增 RED 测试：显式 project + 不同 cwd + project overlay 生效。

## 0.1 全局适配反思（四问）

- Q1 类别：流程能力（修复校验器与运行时共享的真源解析）。
- Q2 职责边界：与既有 registry overlay 机制共享职责；最终判定仍归 `harness_config.py`，本变更只修正 project 传递，不改能力模型。
- Q3 结构性冲突：无反设计；不要求额外工位或额外 IBM 流程。
- Q4 门禁失配：现有 harness gate 测 tool 能力与 cwd 解析耦合；本轮把判据从「cwd 隐式」修正为「project 显式」，与契约一致，不是放宽门禁。

## Input

- raw issue `raw-20261210T120250Z`，gitee IL1YSA，severity P2。
- 本机 project overlay `.freely/acp-tool-config.toml` 与三角色 slot 配置（均已就位）。

## Problem

从项目外调用 `harness-status --project <root>` 时，`_find_project_root()` 忽略 project，向上从 cwd 找到错误的 `.freely/`（或找不到），导致 `<root>/.freely/acp-tool-config.toml` 未合并，自定义 hwdevspace ACP tool 被当作 unknown，三角色校验失败；而在项目内调用则通过。同一项目在不同 cwd 得到相反结论，破坏校验可信度。

## Brainstorm

### Option A（采用）：让 project 显式参与 overlay 解析

- `_find_project_root(registry_path, project=None)`：优先 `FREELY_PROJECT`，其次显式 `project`，最后 cwd 向上查找；`_resolve_registry(registry_path, project=None)` 把 project 透传。
- `harness_status.py::load_registry(project=None)`、`harness_config.py::_registry(project=None)` 传入各自已接收的 project。
- 优点：单一真源，调用方语义一致；未传 project 时行为不变，向后兼容；改动面小。
- 缺点：需要同步三个入口（validate/apply/status）。

### Option B（否决）：在调用方 cd 到 project

- 缺点：shell 侧 workaround，不修根因；import 为库时无 cwd 可切；CI/daemon 仍有陷阱。

### Option C（否决）：把 overlay 路径写死为 registry 同级 `.freely/`

- 缺点：registry 位于 `docs/system/workspace/tools/`，其同级 `.freely/` 不是项目根，路径错误。

## Decision: Option A

理由：让显式 project 成为 overlay 解析的一等输入，保持 registry-as-single-truth 与向后兼容；三入口同步可避免 validator 与 runtime 再次漂移。

## Candidate

- candidate_id: C-20261210T120250Z-A
- status: promoted
- milestone: M-20261210T120250Z-A
