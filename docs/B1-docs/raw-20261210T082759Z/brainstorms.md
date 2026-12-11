# Brainstorms — raw-20261210T082759Z

> 结论：**继续**，单一 candidate `C-20261210T082759Z-A`。这是一个被引入者遗留的 `valid-bug`，且暴露了「工具内部错误被降级成用户配置错误」的错误遮蔽反模式。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - `--base-tool` / `base_tool` → `docs/system/workspace/scripts/runtime/tool-registry-query.py:128-135`、`docs/system/workspace/scripts/runtime/freely:120-155`、`slot_base_tool.py`
  - `Path(` / `from pathlib import Path` → `tool-registry-query.py:21-22`（缺 import）、`tool-registry-query.py:131`（用到 `Path`）
  - `Slot naming convention violation` / `_validate_base_tool_from_slot` → `freely:120-148`；调用点 `freely:13651 / 23201 / 23364`
  - `tool-registry.toml` / `aliases` → `docs/system/workspace/tools/tool-registry.toml`（registry 真源）
- 怀疑多份文档: 是——`tool-registry-query.py`（当前生效 CLI 实现）、`slot_base_tool.py`（共享 resolver 真源）、`freely`（runtime shell 消费方）三者共同定义「slot→base_tool」语义，存在双层实现（Python resolver + shell 校验器）。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/runtime/tool-registry-query.py`（权重：现状，bug 所在）
  - 历史局部文档: `docs/B1-docs/raw-20261209T080757Z/brainstorms.md`（权重：仅背景，记录 `--base-tool` 设计意图）
  - 当前权威恢复点: `docs/system/workspace/scripts/runtime/slot_base_tool.py`（权重：当前真相，`resolve_base_tool`）
- 矛盾清单:
  - `slot_base_tool.py` docstring 声明「Single source of truth … registry-driven base_tool resolution」，但 `tool-registry-query.py` 的 `--base-tool` 分支在真正调用它之前就因缺 `Path` import 崩溃——设计意图（registry 驱动）与现状（Query CLI 不可用）冲突。
  - `freely:129-131` 只按「空结果」打印 `Slot naming convention violation`，把「resolver 未运行 / 崩溃」与「slot 真不合规」两类截然不同的失败折叠为同一句用户配置错误——与 CONSTITUTION「返回码语义化」冲突。
- 二元决策: **继续（附方向）**。证据见 issue.md §结论（`valid-bug`，已在 HEAD 复现 `NameError: name 'Path' is not defined`）。

### 外部锚点（引用原文，至少两类）
- 设计文档: `slot_base_tool.py:1-8` 「Registry-driven base_tool resolution from a slot name … Single source of truth … No hardcoded `[a-z]+` limit」
- 既有同类实现: `raw-20261209T080757Z/candidates.md` `design_verdict: 实现未完成（多处硬编码）` → `next_action: 共享 resolver + 三处接入 + 单测`
- 门禁/规范: `docs/CONSTITUTION.md:235` 「CLI 返回码必须语义化（0=成功，非0=各类错误）」
- 现状证据: `tool-registry-query.py:21-22` 只 `import os / import sys`，`:131` `str(Path(__file__).resolve().parent)` → 实测 `NameError`，exit 1

### 判定（五选一，必须给证据）
**bug**（实现偏差）。引入者 `raw-20261209T080757Z`（commit `45e26d4e2`）落地 `--base-tool` 分支时遗漏 `from pathlib import Path`；下游 `freely:154` 用 `2>/dev/null` 吞掉 stderr，把工具崩溃伪装成用户命名违规。

### 与既有断言的冲突
有。与 `freely:129-131` 的既有错误文案（「Slot naming convention violation」）冲突——该文案在「resolver 崩溃」场景下是**错的**，会误导用户改一个本来合规的 slot。应当为它引入「registry 查询失败」这一独立失败分支，而非复用「命名违规」。

### 影响面
- `docs/system/workspace/scripts/runtime/tool-registry-query.py`（补 import + 失败信号）
- `docs/system/workspace/scripts/runtime/freely`（`_slot_base_tool` 不再静默吞 stderr；`_validate_base_tool_from_slot` 区分两类失败）
- 契约：`--base-tool` 失败语义从「空串→命名违规」变为「非零退出 + 明确 stderr」

## 0.1 全局适配反思（四问）
- Q1 类别: 治理元数据修复 / 流程能力（slot 解析与错误归因，属 runtime 流程能力）
- Q2 职责边界: 与 `slot_base_tool.py`（resolver 判定）与 `_validate_base_tool_from_slot`（消费方门禁）共享职责；最终「slot 是否合规」的判定归 `resolve_base_tool`，门禁只负责呈现与放行/拒绝，不得自行推断错误原因
- Q3 结构性冲突: 无——不要求「每文档一工位」或「每次同步走 IBM」；本修复落在既有 resolver 链路内
- Q4 门禁失配: 现有门禁测「命名存在性/路径」，本轮改的是「失败归因语义」；需补断言钉住「registry 查询失败 ≠ slot 不合规」，不绕过也不放宽门禁

## 1. Brainstorm

### Option A（采用）：补 import + 区分两类失败
1. `tool-registry-query.py` 顶部补 `from pathlib import Path`。
2. `_slot_base_tool` 不再 `2>/dev/null` 吞 stderr；当 query 非零退出时，把失败向上传为「registry query failed」。
3. `_validate_base_tool_from_slot` 区分「registry 查询失败（工具错误）」与「slot 不合规（用户错误）」，后者才报 `Slot naming convention violation`。

### Option B（否决）：只补 import
只修 `NameError`，但保留 `2>/dev/null` 遮蔽；未来 registry 文件缺失/损坏/import 错误仍会被误报成「用户命名违规」。治标不治本。

### Option C（否决）：移除 `--base-tool` 分支
回退 `raw-20261209T080757Z`，退回硬编码 `[a-z]+` 解析，重新引入「新增 ACP 不改源码」已被证伪的问题。

## 2. Decision: Option A
- 理由: 补 import 消除即时崩溃；拆失败语义消除「工具错误→用户错误」的错误遮蔽，二者是同一根因（`--base-tool` 失败路径无守卫）的一体两面。
- scope: 单一 candidate，两个关联改动面（query CLI + runtime 校验器），不拆。

## 3. Candidate
- candidate_id: C-20261210T082759Z-A
- status: promoted
- milestone: M-20261210T082759Z-A
- promoted_issue_id: I-20261210T082759Z-A