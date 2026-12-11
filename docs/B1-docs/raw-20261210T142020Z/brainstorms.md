---
b1_id: B1-20261210T142020Z
phase_state: completed
source_raw: raw-20261210T142020Z
produced_candidate: C-20261210T142020Z-A
created_at: 2026-12-11
---

# B1_IBM: milestone-close bin 脚本缺执行位

## 0. 设计意图审计（先于方案）
### B0 前置
- 关键词族: `milestone-close` → `bin/milestone-close`（git mode 100644）、`bin/freely`（exec "$ROOT_DIR/bin/milestone-close"）；`core.fileMode` → 本仓配置 false，chmod 不入索引。
- 怀疑多份文档: 否。单一事实：git 索引模式 100644。
- 三类分层: 当前实现 `bin/freely` 直接 exec；声明 `AGENTS.md:16` 把 milestone-close 列为命令；真源 git index mode。
- 矛盾清单: AGENTS 声明命令可用，但新 checkout 中 exec 失败。
- 平台广搜: github #5367（本 raw，OPEN）；gitee 副本（读取 degraded 记 debt）。
- 二元决策: **继续（附方向）**。证据：GitHub https://github.com/chatterzhao/freely/issues/5367 原文「`bin/milestone-close` 在 git 索引中的模式是 `100644`（非可执行）」；本地可证伪断言「git ls-files -s bin/milestone-close 为 100644」验证结果=支持（实测 `100644 d9ce19b...`）；方向=改索引模式为 100755 + bin/freely 用 exec bash 调用。

### 外部锚点
- `git ls-files -s bin/milestone-close` → `100644`。
- raw 复现：新 checkout `freely milestone-close` 报 Permission denied。
- 判定: **实现未完成（bug）**；与既有断言无冲突；影响面 bin/freely 与 bin/milestone-close 模式。

## 0.1 全局适配反思
Q1 流程能力；Q2 wt-close/milestone-close 职责不变，仅修可执行性；Q3 无结构性冲突；Q4 门禁维度为文件可执行性，用 RED 测试锁定。

## Input / Problem / Brainstorm / Decision
- 本仓 core.fileMode=false，新增 bin 脚本以 100644 入库，bin/freely 直接 exec 依赖执行位。
- Option A（采用）: git update-index --chmod=+x 提交 + bin/freely 改 exec bash 双保险。
- Option B（否决）: 仅 chmod 工作树 —— fileMode=false 不入索引，无效。
- 决策: Option A。

## Acceptance
- git ls-files -s bin/milestone-close 显示 100755。
- freely milestone-close --help 在新 checkout 可通过 bash 调用。
