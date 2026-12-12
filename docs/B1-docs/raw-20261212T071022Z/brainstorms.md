---
b1_id: B1-20261212T071022Z
phase_state: completed
source_raw: raw-20261212T071022Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL2B6C
produced_candidate: C-20261212T071022Z-A
created_at: 2026-12-12
---

# B1_IBM: wt-adopt-pr 空字段解析

> 结论：**继续**，单一 candidate `C-20261212T071022Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：wt-adopt-pr / fetch-pr / head_clone_url / IFS tab → worktree/wt-adopt-pr、platform-adapter.fetch_pr。
- 三类分层：设计真源 raw-20261211T055438Z（PR 单一 API owner）；当前解析代码；真实复现（gitee:351）。
- 二元决策：**继续**。证据：https://gitee.com/zhaoquan/freely/issues/IL2B6C 与本地 stub 复现字段左移。
- 判定：bug（解析口径不安稳）。
- 影响面：所有 gitee 同仓 PR 无法 adopt，接手路径阻断。

### 0.1 全局适配反思（四问）
- Q1 类别：CLI 解析；Q2 职责边界：平台读归 adapter，解析归 CLI；Q3 复用判定：保留 tab 格式，仅加占位；Q4 反向贡献：占位解析模式可复用。

## 1. 根因分析
- bash read 折叠连续 tab，空字段被吞，后续字段左移。

## 2. 方案评估
- 方案 A（选定）：空字段输出占位符，读取后还原。
- 方案 B：换分隔符。否决——title 可能含分隔符，仍不稳。
- 方案 C：跳过空字段。否决——破坏字段序。

## 3. 结论
继续，单一 candidate。验收：stub 测试 1/1 OK，base_ref 正确。
