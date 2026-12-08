---
b1_id: B1-20261207T100345Z
phase_state: completed
source_raw: raw-20261207T100345Z
produced_candidate: C-20261207T100345Z-A
created_at: 2026-12-08
---
# B1_IBM: 跨平台契约单一真源 + 门禁接线
## 0. 设计意图审计
关键词：cross-platform-gate / CP-001~006 / CI_CORE / pr-create-guarded / CROSS_PLATFORM_CONTRACT / wbs.bash / encoding。
分层：cross-platform-gate.py 已实现规则（raw-20261202T095732Z）但不在 CI_CORE/pr-create/pre-commit；CP-005 错误排除含 bash 行；约束不在 AI 必读文档。
锚点：raw-20261202T095732Z PRD「六类规则来自已实证 Windows 失败」；raw-20261205T074157Z 格式迁移；raw-20261207T095011Z 裸 bash WSL 启动器；AGENTS.md 强制 workflow skill。
判定：有设计未接线（核心）+ 规则设计过时 + 约束未进必读上下文。
## 0.1 四问
Q1 跨平台约束稳定传递；Q2 与 gate/CI/AI 引导共享职责，契约文档为真源、gate 为执行；Q3 无反设计；Q4 单一真源 + fail-closed 门禁，不放宽规则。
## Decision: 单一真源文档 + 修 CP-005 + 契约规则 CP-007 + 存量清理 + 门禁接线（CI_CORE/pr-create/freely 命令）+ 引导固化。CP-007 因 36 个存量 .py 违规暂为契约规则不自动扫描（不放宽既有规则）。
## Candidate
- candidate_id: C-20261207T100345Z-A
- status: absorbed
- milestone: M-20261207T100345Z-A
