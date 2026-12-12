---
b1_id: B1-20261211T163827Z
phase_state: completed
source_raw: raw-20261211T163827Z
source_url: https://github.com/chatterzhao/freely/issues/5528
produced_candidate: C-20261211T163827Z-A
created_at: 2026-12-12
---
# B1_IBM: wt-create doing 认领 TOCTOU 竞态
## 0. 设计意图审计
- 关键词族表: wt-create doing 决策链；platform-adapter wt-claim-decision platform_claimed 快照；本地 doing-claims 记录
- 三类分层: check+claim 两次平台调用（TOCTOU）；CAS（平台不支持）；本地 doing 缓存（稳定）
- 矛盾清单: doing-status 确认空闲→wt-create 被拒（另一沙箱抢占）；缺少本地稳定缓存致反复平台往返
- 二元决策：**继续**（单一 candidate C-20261211T163827Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL2954 原文「check→claim 窗口内另一沙箱完成认领」；证伪断言「本地 doing 稳定缓存 + marked_at 可缩小抢占窗口并支持 1h steal 判断」经 16 ok + CLI 端到端验证成立。
### 外部锚点
- raw-20261211T163835Z（本地 doing 稳定存储实现，本 raw 复用其 doing_local_state）
- 判定: 竞态 + 缓存缺口。影响面: 复用 163835Z 的 doing_local_state.py + CLI + scan 合并。
### 0.1 全局适配反思
- Q1: 抢占窗口。Q2: 复用 163835Z 实现，不重复造轮子。Q3: 无冲突。Q4: 不放宽门禁。
### 治理动作
- **继续**：C-20261211T163827Z-A → B2 → 测试 → pr-create。
