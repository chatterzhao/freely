---
b1_id: B1-20261211T073616Z
phase_state: completed
source_raw: raw-20261211T073616Z
source_url: https://github.com/chatterzhao/freely/issues/5394
produced_candidate: C-20261211T073616Z-A
created_at: 2026-12-11
---

# B1_IBM: doing 标签时间可观测与接管刷新

> 结论：**继续**，单一 candidate `C-20261211T073616Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：`doing_status` / `claim_doing` / `release_doing` → platform-adapter.py；`operate_logs` / `timeline` → Gitee/GitHub API；`doing_since` → merge_lane.py；`freely-doing` → bin/。
- 三类分层：历史先例 raw-20261204T134806Z（租约）、raw-20261208T152157Z（超时接管）；当前实现 platform-adapter doing_*；当前缺口 CLI/时间/接管。
- 矛盾清单：标签时间无生产者 → `classify_pr` 的 doing_since 永远为空 → 超时接管不可判定；重复 add 幂等 → 接管时间不刷新 → 多人疯抢。
- 二元决策：**继续**。证据：https://github.com/chatterzhao/freely/issues/5394（平台可读时间原文）；https://gitee.com/zhaoquan/freely/issues/IL256Y。
- 判定：bug + 缺失能力（协调原语不完备）。
- 影响面：多 agent 任务认领、wt-close 释放、merge lane 接管判定。

### 0.1 全局适配反思（四问）
- Q1 类别：运行时协调（doing 标签）能力缺口。
- Q2 职责边界：平台读写归 platform-adapter；纯判据归独立模块；CLI 只做分发。
- Q3 复用判定：复用现有 handler.add_label/remove_label、doing_status、_api；不新造第二套标签语义。
- Q4 反向贡献：doing_since 生产者是可复用能力，落 scripts/sync 并暴露 CLI。

## 1. 根因分析
- `doing_status()` 只回 bool（platform-adapter.py:1916），时间不可读。
- 无 remove-then-add 接管原语；重复 add 幂等导致时间陈旧。
- `doing_since` 无生产者，merge_lane 无法判定超时。

## 2. 方案评估
- 方案 A（选定）：独立 `doing_label_api.py` 提供纯判据 + fail-closed 读取 + 接管计划 + doing_since；platform-adapter 加 `doing-api`/`doing-since` CLI；freely-doing 暴露 api/since。
- 方案 B：直接改 doing_status 大函数塞时间字段。否决——单体脚本债务，且难做无网络单测。
- 方案 C：只补 CLI 不补判据。否决——无法验证「已被他人接手」。

## 3. 结论
继续，单一 candidate。验收：4 条 AT 全绿；读失败 degraded 不当作 absence；接管 remove→add 有审计；doing_since 产出时间。
