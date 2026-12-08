---
candidate_id: C-20261104T080145Z-A
status: promoted
source_raw: raw-20261104T080145Z
created_at: 2026-11-04
milestone: M-20261104T080145Z-A
---
# Candidates

## C-20261104T080145Z-A: ACP bridge 实现标识与错误分类

- candidate_format_version: v2
- title: ACP bridge 双实现 fallback 可观测性与失败暴露
- status: promoted
- design_verdict: 实现不完整
- anchor_refs:
  - brainstorms.md §0 实现源码：acp-bridge.py:4-6「Routes to acp_bridge_v2.py (SDK-based) by default. Set FREELY_ACP_USE_SDK=0...」
  - brainstorms.md §0 验收：issue.md「GREEN：每个 ACP session 记录 acp_impl，日志可查」「GREEN：SDK 调用失败时不再静默回退，必须有错误码」
  - brainstorms.md §0 同类实现：ensure-acp-binary（工具缺失整段跳过、只留 warn）
- decision_reason: 入口只做 SDK import 可用性检查，缺少实现标识持久化、不可用/调用失败分类、结构化告警与契约测试，导致真实缺陷被 fallback 掩盖。
- next_action: B2 物化 I-20261104T080145Z-A → RED（证明 fallback 掩盖失败）→ dev 实现 acp_impl + 错误分类 + 告警 + 契约测试 → GREEN → PR → merge → wt-close
- revisit_trigger: 若 acp_bridge_v2 已原生支持 acp_impl 与错误码，或本 issue 被其他 lane 收敛
- non_goals: 移除 legacy 实现（破坏 FREELY_ACP_USE_SDK=0 兼容）；强迫用户切 SDK；放宽任何门禁
- acceptance_criteria:
  - AC-1: 每个 ACP session 在元数据与日志中记录 acp_impl=sdk|legacy，可查询
  - AC-2: SDK 不可用（ImportError/二进制缺失）才允许 fallback；SDK 调用失败必须抛错并带明确错误码，不静默回退
  - AC-3: fallback 发生时输出结构化告警（含原因 + 降级路径），并计入指标
  - AC-4: 双实现补同一组契约测试，行为差异显式声明
- promotion_gate: B2 文档齐备 + RED 先于实现 + GREEN 全绿
- open_questions: []
- acceptance_reviews:
  - reviewer: self
  - mode: self-review
  - summary: B0 广搜确认根因在 acp-bridge.py 入口路由；平台双副本为同一 raw（IKSWC0/#4173），历史 raw 均 absorbed 无 open 断言；Option B/C 因破坏兼容/不满足验收被排除
  - verdict: pass
- promoted_issue_id: I-20261104T080145Z-A
- promoted_issue_path: docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z/issues/I-20261104T080145Z-A.md
- milestone: M-20261104T080145Z-A
- session_refs: []
