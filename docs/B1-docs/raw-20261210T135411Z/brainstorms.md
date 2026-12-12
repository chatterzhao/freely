---
b1_id: B1-20261210T135411Z
phase_state: completed
source_raw: raw-20261210T135411Z
source_url: https://github.com/chatterzhao/freely/issues/5352
produced_candidate: C-20261210T135411Z-A
created_at: 2026-12-12
---

# B1_IBM: PR gate 的 unknown 语义

> 结论：**继续**，单一 candidate `C-20261210T135411Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：pr-open-check / no open PR found / sync-debt / intake → platform-adapter、pr-merge-guarded、sync-debt.py。
- 三类分层：设计真源 raw-20261207T072749Z（intake 永不作事实源）；adapter 已 fail-closed；shell gate 折叠 unknown。
- 二元决策：**继续**。证据：https://github.com/chatterzhao/freely/issues/5352 实测 github 40s 超时、gitee PR 存在却阻断。
- 判定：bug（unknown 当 absence）。
- 影响面：intake 抖动即阻塞自举合并。

### 0.1 全局适配反思（四问）
- Q1 类别：门禁判定；Q2 职责边界：adapter 负责读，shell 负责决策；Q3 复用判定：复用 sync-debt.py 与 pr-open-check 退出码；Q4 反向贡献：decide() 纯函数可复用。

## 1. 根因分析
- shell 只认 adapter_rc==0，其余一律 pr_found=0 → exit1 被误判为确认无 PR。

## 2. 方案评估
- 方案 A（选定）：显式 decision helper，exit1 记债继续。
- 方案 B：intake 不可达时跳过 PR gate。否决——无法审计。
- 方案 C：重试直到超时。否决——仍把 unknown 当 absence。

## 3. 结论
继续，单一 candidate。验收：3/3 OK；exit2 仍硬阻断。
