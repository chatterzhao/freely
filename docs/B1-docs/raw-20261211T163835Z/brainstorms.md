---
b1_id: B1-20261211T163835Z
phase_state: completed
source_raw: raw-20261211T163835Z
source_url: https://github.com/chatterzhao/freely/issues/5533
produced_candidate: C-20261211T163835Z-A
created_at: 2026-12-12
---
# B1_IBM: 本地 scan 记录被覆盖，doing 标签无稳定落点
## 0. 设计意图审计
- 关键词族表: task-source-scan 覆盖 manager-task-source-scan-latest.json；doing-claims/ 本地记录；doing-status CLI
- 三类分层: scan 快照（每次覆盖）；本地 doing 记录（稳定但无 CLI 手动打标）；平台 label
- 矛盾清单: agent 手写非标准字段下次 scan 丢失；多沙箱无法共享"被占"事实；marked_at 无稳定位置
- 二元决策：**继续**（单一 candidate C-20261211T163835Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL2956 原文「没有官方 doing 标记字段，也没有对应 CLI 写入口」；证伪断言「独立 state 文件 + scan 只读合并可稳定承载 doing 标签与 marked_at」经 16 ok（含 stale 1h、scan 只读、幂等）验证成立。
### 外部锚点
- raw-20261211T163827Z（TOCTOU 竞态，共享本地缓存诉求）
- doing-claims/ 现有本地记录（本 raw 提供官方 CLI + 独立 state 文件）
- 判定: 设计缺口（稳定状态 + CLI）。影响面: doing_local_state.py + bin/freely-doing + runtime dispatch + task-lifecycle-scan.py。
### 0.1 全局适配反思
- Q1: 无稳定 doing 存储。Q2: 独立模块，不改平台语义。Q3: 与 doing-claims 并存不冲突。Q4: scan 合并只读，不改任务集合。
### 治理动作
- **继续**：C-20261211T163835Z-A → B2 → 测试 → pr-create。
