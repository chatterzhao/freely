---
b1_id: B1-20261211T171340Z
phase_state: completed
source_raw: raw-20261211T171340Z
source_url: https://github.com/chatterzhao/freely/issues/5509
produced_candidate: C-20261211T171340Z-A
created_at: 2026-12-12
---
# B1_IBM: test-gate 上游对齐在并行推送下使 wt-close 无法收口
## 0. 设计意图审计（先于方案）
- 关键词族表: _assert_upstream_aligned → bin/test-gate:38；严格 behind>0 fail → :52；证据绑定 LAWS.md:75
- 三类分层: 严格相等（当前）；祖先关系+代码一致（期望）；跳过对齐（禁止）
- 矛盾清单: 并行 dogfood 下 origin/develop 是移动靶，docs-only 新提交使证据反复过期，wt-close 永久阻塞
- 二元决策：**继续**（单一 candidate C-20261211T171340Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL296L 原文「origin/develop 每隔几秒就有新提交，test-gate 反复失败」；证伪断言「docs-only 上游 delta 不改被测代码，绑定当前 HEAD 的证据仍真实」经 RED→GREEN（新增 docs-only 用例 RED fail、GREEN 3 ok）+ fail-closed 回归 33 ok 验证成立。
### 外部锚点
- bin/test-gate:38-70 对齐检查；docs/LAWS.md:75 对齐律
- raw-20261207T083400Z（证据真实性，本 raw 不放宽）
- 判定: 对齐策略过严（移动靶）。影响面: bin/test-gate + 测试。
### 0.1 全局适配反思（四问）
- Q1: 移动靶致证据过期。Q2: 修复仍在 test-gate 对齐函数内。Q3: 无冲突。Q4: 不放宽真实性——任何代码 delta 仍需对齐；仅 docs-only 容忍。
### 治理动作
- **继续**：C-20261211T171340Z-A → B2 → 测试 → pr-create。
