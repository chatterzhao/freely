---
b1_id: B1-20261207T125145Z
phase_state: completed
source_raw: raw-20261207T125145Z
produced_candidate: C-20261207T125145Z-A
created_at: 2026-12-08
---
# B1_IBM: feedback edit 本地无文档时元数据丢失
## 0. 设计意图审计
关键词：feedback edit / discovery fallback / workflow_kind / parse_machine_metadata / platform_body / freely-raw-meta。
分层：feedback_edit_discovery.py:render 构造 4 字段 + workflow_kind:raw；runtime/freely:25205 edit 分支用 YAML frontmatter 直写平台；issue_create_contract.py:183/243 统一契约。
矛盾：平台 body 现行 HTML 注释格式，edit 却用 YAML 覆盖；discovery 只从 search 拿 number/title/url，不读真实 body。
锚点：raw-20261205T074157Z（格式迁移）、raw-20261206T081327Z（discovery 存在性）、issue_create_contract.parse_machine_metadata/platform_body 单一真源。
判定：实现不完整（fallback 未保真）。
## 0.1 四问
Q1 平台元数据保真；Q2 与 issue_create_contract 共享解析/投影职责，discovery 拥有 edit 临时文档构造；Q3 无反设计；Q4 统一契约避免第二套格式。
## Decision: discovery 回读平台 body 解析真实 metadata/workflow_kind；edit 用 platform_body 投影。
## Candidate
- candidate_id: C-20261207T125145Z-A
- status: promoted
- milestone: M-20261207T125145Z-A
