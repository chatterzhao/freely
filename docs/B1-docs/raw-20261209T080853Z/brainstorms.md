---
b1_id: B1-20261209T080853Z
phase_state: completed
source_raw: raw-20261209T080853Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1N4D
produced_candidate: C-20261209T080853Z-A
created_at: 2026-12-09
---

# B1_IBM: 绝对路径超 260 字符时 Python I/O 失败

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族（搜 docs/ bin/ .freely/）:
  - 机制/常量：MAX_PATH / 260 / longpaths / `\\?\` → `docs/CROSS_PLATFORM_CONTRACT.md`（零命中）、git config。
  - 函数：`read_text` / `write_text` / `Path.exists` → `docs/system/workspace/scripts/quality/docs-migrate.py`、`docs_validate.py`、`lifecycle/meta_scaffold.py` 等 20+ 文件。
  - 命令/门禁：`check-cross-platform` / CP-00x → `docs/system/workspace/scripts/quality/cross-platform-gate.py`、`bin/freely`。
  - raw key：raw-20261209T080853Z（本条）、raw-20261209T075227Z（依赖：CLI 入口）。
- 怀疑多份文档：契约（CROSS_PLATFORM_CONTRACT）、git config（core.longpaths=true）、各脚本直接 I/O 三份；git 能处理不代表 Python 能处理。
- 三类分层表:
  - 当前生效实现：`docs-migrate.py` 直接用 `path.read_text()` / `exists()`；`cross-platform-gate.py` CP-001..007 无路径长度规则。
  - 历史局部文档：`utf8-env.sh` 只设 PYTHONUTF8/PYTHONIOENCODING——仅背景，不解决路径长度。
  - 当前权威恢复点：raw 实测表（扩展长度前缀唯一可行；chdir/相对路径无效；8.3 短名禁用）与验收四条。
- 矛盾清单：git core.longpaths=true 与契约零规则并存 → Python 侧静默漏检；单测用短 tmp 路径掩盖缺陷。
- 二元决策：**继续**。方向：契约补规则 → 共享 I/O 封装（扩展长度前缀）→ 门禁 CP-008 → 修 docs-migrate 并加深层真实路径用例。

### 外部锚点（引用原文，至少两类）
- 实测证据（raw 原文）：「`open("\\\\?\\" + abs)` 扩展长度前缀 → OK；`GetShortPathNameW` → 返回 0」。
- 危害证据（raw 原文）：「`Path.exists()` 对超长路径返回 False……fail-open，比崩溃更危险」。
- 契约现状：`docs/CROSS_PLATFORM_CONTRACT.md` grep `260` / `MAX_PATH` / `longpaths` 零命中。
- 门禁源码：`cross-platform-gate.py` RULE_HELP 仅 CP-001..007，无路径长度维度。

- 判定：**实现偏差 + 契约缺失**（契约无规则，实现未按 Windows 路径语义处理）。
- 与既有断言的冲突：无；新增 CP-008 不削弱既有规则。
- 影响面：契约、共享 I/O 封装、门禁、docs-migrate、单测。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力 + 治理元数据（跨平台契约）。
- Q2 职责边界：契约唯一真源 CROSS_PLATFORM_CONTRACT；gate 引用不重复写规则；helper 是唯一 I/O 入口。
- Q3 结构性冲突：按字面做「全仓所有脚本零直接 I/O」会超大范围；采用 rollout enforced-set，先覆盖 docs-migrate，避免反设计。
- Q4 门禁失配：旧门禁测 shell/编码维度，本轮新增路径长度维度，先改判据模型（CP-008）再落地。

## Input
- raw-20261209T080853Z（IL1N4D / #5193），P1。Windows 绝对路径 267 字符导致 pathlib I/O 失败且 `exists()` 静默 False。

## Problem
Windows MAX_PATH 未被 Python 自动处理；契约零规则、门禁零检测、docs-migrate 直接 I/O 且单测用短路径掩盖。

## Brainstorm
### Option A: chdir + 相对路径 / 8.3 短名
- raw 已实测排除（内部仍解析绝对路径；短名禁用）→ 否。
### Option B: 契约 + 共享 longpath_io + CP-008 + docs-migrate 修复 + 深层用例
- 单点真源、可测、渐进 rollout。选 B。

## Decision: Option B
- 理由：扩展长度前缀是 raw 实测唯一可行路径；共享封装避免 20+ 脚本各自重复。

## Candidate
- C-20261209T080853Z-A（promoted，M-20261209T080853Z-A）
