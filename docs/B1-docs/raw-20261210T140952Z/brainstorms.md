# Brainstorms — raw-20261210T140952Z

> 结论：**继续**，单一 candidate `C-20261210T140952Z-A`。SDK 可用但 v2 入口已被刻意删除，入口点仍把缺失当硬失败，导致所有 ACP 角色静默不可用。

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- `ACP_SDK_V2_MISSING` / `acp_bridge_v2.py` → `docs/system/workspace/scripts/runtime/acp-bridge.py:26-32`；git tree 无该文件。
- `FREELY_ACP_LEGACY_FALLBACK` / `FREELY_ACP_USE_SDK` → `acp-bridge.py:23-24`、`acp-bridge.py:33-37`（legacy 分支）。
- `no delegated worker session` → `pr-review-guarded` 的上游回退提示（症状，被吞的错误）。
- 历史提交 `3a3eca930 refactor: Phase 1 final — SDK as hard requirement, no config fallback` 删除了 `acp_bridge_v2.py`，但入口点未同步更新。
- 分层表：当前生效 `acp-bridge.py`（bug 所在）；历史局部 `0b85a99a2`（v2 引入）；权威恢复点 `acp-bridge.py` 内嵌 legacy 实现（同文件下半部）。
- 矛盾：代码意图（SDK 硬要求）与仓库现状（v2 文件不存在）冲突；最终语义应为「SDK 可用但 v2 入口缺席 → 显式回退 legacy + 可操作诊断」，而非静默 SystemExit。
- 二元决策: **继续（修 bug）**。证据（原文引用 + 实测证伪）：`acp-bridge.py:31-32` 原文「raise SystemExit("ACP_SDK_V2_MISSING")」；commit `3a3eca930`「SDK as hard requirement, no config fallback」删除 v2 入口；实测 `python3 docs/system/workspace/scripts/tests/unit/test-acp-bridge-v2-missing-fallback.py` 在基线触发 `AssertionError: hard-failed on missing v2 entry (bare SystemExit)`，修复后输出 OK_NO_SYSTEMEXIT/OK_LEGACY_PATH/OK_DIAGNOSTIC。证伪结论：若 SDK 不可导入则走既有 ImportError→legacy 分支，本修复不改变该路径，故不存在"修复引入回归"的替代解释。后继：`freely wt-create --raw-key 20261210T140952Z` → B2 物化 I-20261210T140952Z-A → RED/GREEN → PR 合并 develop。

### 外部锚点（引用原文，≥2）
- `acp-bridge.py:4-5`「Set FREELY_ACP_LEGACY_FALLBACK=1 to force legacy mode」。
- `acp-bridge.py:31-32`「raise SystemExit("ACP_SDK_V2_MISSING")」。
- commit `3a3eca930` 标题「SDK as hard requirement, no config fallback」。
- `docs/CONSTITUTION.md`「CLI 返回码必须语义化」。

### 判定（五选一）
**bug**（实现偏差）：Phase 1 final 重构删除 v2 入口后，入口点保留了对它的硬依赖，使 SDK 可用环境的全部角色启动失败，且错误被上层降级成模糊提示。

### 影响面
- `docs/system/workspace/scripts/runtime/acp-bridge.py`（v2 缺失时回退 legacy + 输出诊断）
- 新增回归测试钉住「SDK 可导入 + v2 缺失 → 不 SystemExit，走 legacy」。

## 0.1 全局适配反思（四问）
- Q1 类别：runtime 能力（ACP 桥可用性）。
- Q2 职责边界：入口点负责选路，legacy 实现已在同文件；不新增第二套桥。
- Q3 结构性冲突：无。
- Q4 门禁失配：需补一条断言钉住回退分支，不绕过任何门禁。

## 1. Brainstorm
- Option A（采用）：v2 入口缺失时记录 `sdk_v2_entry_missing` 指标、输出可操作 stderr、回退同文件 legacy 实现。
- Option B（否决）：恢复历史 `acp_bridge_v2.py` —— 与 `3a3eca930` 的重构意图相悖，重新引入已被刻意移除的入口。

## 2. 收敛与决策
采用 Option A；candidate `C-20261210T140952Z-A` 进入 B2。
