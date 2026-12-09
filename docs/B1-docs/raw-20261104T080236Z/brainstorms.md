---
b1_id: B1-20261104T080236Z
phase_state: completed
source_raw: raw-20261104T080236Z
produced_candidate: C-20261104T080236Z-A
created_at: 2026-11-04
---
# B1_IBM: 文档 schema 从 gate 常量抽取
## 0. 设计意图审计
- 关键词族：pretests-gate 常量 → quality/pretests-gate:71-111；skill 枚举表 → B2 SKILL.md:393；「从 gate 源码提取」grep。
- 三类分层：当前实现（5 处复制）/ 历史局部（LAWS 只写要求）/ 权威（contracts/doc-schema YAML）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKSWCF ：字段变更需同步 5 处且无权威。
- 外部锚点：issue 原文「真正的 schema 隐在 gate 源码常量里」；gate 常量逐字命中。
- 判定：实现未完成（无独立 schema 工件）。
## 0.1 四问
Q1 流程能力；Q2 gate 拥有校验，schema 拥有定义；Q3 无反设计；Q4 不绕过门禁，新增可检测维度。
## Decision: contracts/doc-schema/pre-tests.yaml 为枚举真源；gate 从 schema 加载；freely docs validate 批量校验（基线不阻塞）。
## Candidate
- candidate_id: C-20261104T080236Z-A
- status: promoted
- milestone: M-20261104T080236Z-A
