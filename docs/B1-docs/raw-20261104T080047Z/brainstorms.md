---
b1_id: B1-20261104T080047Z
phase_state: completed
source_raw: raw-20261104T080047Z
produced_candidate: C-20261104T080047Z-A
created_at: 2026-11-04
---
# B1_IBM: 收敛入口文档链路
## 0. 设计意图审计
- 关键词族：README 18+ 文档 / 首跳 / 文档层级 / check_entry_links.py。
- 三类分层：当前实现（多入口分散）/ 历史局部（各 skill 自述流程）/ 权威（单一 QUICKSTART + 链接检查）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IKSWB5 ：首跳需读大量文档、易漏约束。
- 外部锚点：issue 原文「README 引用 18+ 文档」；仓库 README 实际引用。
- 判定：实现未完成（无单一入口）。
## 0.1 四问
Q1 开发治理；Q2 AGENTS.md 是项目入口，QUICKSTART 是单一首跳；Q3 无反设计；Q4 不绕过门禁，新增链接检查。
## Decision: docs/QUICKSTART.md ≤80 行覆盖四件事；check-entry-links 保证链接有效。
## Candidate
- candidate_id: C-20261104T080047Z-A
- status: promoted
- milestone: M-20261104T080047Z-A
