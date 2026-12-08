---
b1_id: B1-20261128T123607Z
phase_state: completed
source_raw: raw-20261128T123607Z
produced_candidate: C-20261128T123607Z-A
created_at: 2026-11-28
---
# B1_IBM: 批次② implementation-in-bin 迁移
## 0. 设计意图审计
- 关键词族：bin-projections.yaml implementation-in-bin → check-bin-projection；5 个入口 → scripts/agents|runtime。
- 三类分层：当前实现（5 个 bin 文件仍含实现）/ 历史局部（批次①已迁移 3 条）/ 权威（bin 是投影层，真源在 scripts/**）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKYOXS ：bin 承载业务逻辑违反投影层契约。
- 外部锚点：registry 原文「business implementation still in bin/」；check-bin-projection 5 条 violation。
- 判定：实现未完成。
## 0.1 四问
Q1 流程能力；Q2 registry 拥有分类，scripts 拥有实现；Q3 无反设计；Q4 不绕过门禁，用 lint 验证债务下降。
## Decision: 5 个入口实现迁到 scripts，bin 变 ≤8 行投影，registry 删除条目。
## Candidate
- candidate_id: C-20261128T123607Z-A
- status: promoted
- milestone: M-20261128T123607Z-A
