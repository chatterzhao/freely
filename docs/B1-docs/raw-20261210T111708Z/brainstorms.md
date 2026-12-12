# Brainstorms — raw-20261210T111708Z

## 0. 设计意图审计（先于方案）

关键词广搜：`task-scan`、`cmd_task_source_scan`、`task-source-scan`、`unknown command`。命中：当前 `docs/system/workspace/scripts/runtime/freely:27282` 含 `task-scan) cmd_task_source_scan "$@" ;;`，即公开别名已实现；git log 显示 `2f1f04cc1 fix: dispatch freely task-scan to lifecycle scan (raw-20261210T111642Z)`。

三类分层：当前生效实现 = task-scan → cmd_task_source_scan 别名（commit 2f1f04cc1）；历史局部 = 本 raw 记录的「未 dispatch」旧状态；权威恢复点 = raw-20261210T111642Z 的实现与合并。

矛盾清单：本 raw 描述「无实现」与当前代码「已有 dispatch」冲突；后者更新，故旧描述失效。

二元决策：**dropped** —— 诉求（task-scan 别名）已由 `2f1f04cc1` / `raw-20261210T111642Z` 覆盖，无独立实现价值。

### 0.1 全局适配四问
- Q1 类别：文档/命令契约（已由他人修复）。
- Q2 职责边界：别名委托 `cmd_task_source_scan`，单一真源。
- Q3 结构性冲突：继续实现会产生第二套别名实现。
- Q4 门禁失配：无。

## discovery
本 raw 提出于 2026-12-10T11:17:08Z；同一 root cause 的 `raw-20261210T111642Z` 已实现并合并（commit 2f1f04cc1），当前 `freely task-scan --json` 可用。本条为重复跟踪项。

## research（覆盖者证据）
- 实现：`git log -S 'task-scan) cmd_task_source_scan'` → `2f1f04cc1`（raw-20261210T111642Z）。
- 现状：`docs/system/workspace/scripts/runtime/freely:27282` 已 dispatch；本会话实际成功执行 `freely task-scan --json` 得到 lifecycle-v3 scan JSON。

## decision
判定 **dropped**（诉求已被其他 issue/实现覆盖）。证伪原文见 `https://github.com/chatterzhao/freely/issues/5259`（相关 task-scan 讨论）；本会话复现命令 `freely task-scan --json` 成功。evidence token: https://gitee.com/zhaoquan/freely/issues/IL1YGV 。

Decision: dropped，理由为已被 2f1f04cc1 覆盖；平台副本在 B1 终态提交后关闭。
