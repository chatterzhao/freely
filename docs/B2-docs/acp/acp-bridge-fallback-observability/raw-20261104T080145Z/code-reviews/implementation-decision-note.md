# Implementation Decision Note — I-20261104T080145Z-A

- owner_issue: I-20261104T080145Z-A
- source_candidate: C-20261104T080145Z-A
- verdict: pass
- review_scope: acp-bridge.py entry routing, failure classification, acp_impl observability

- decision: 入口记录 acp_impl + 错误分类 + 结构化告警 + 双实现契约测试
- rationale: 根因在 acp-bridge.py 入口只做 SDK import 可用性检查，缺实现标识与失败分类；移除 legacy 会破坏 FREELY_ACP_USE_SDK=0 兼容；仅加日志不满足"调用失败有错误码"验收。
- alternatives_rejected:
  - 移除 legacy：破坏现有用户，违反边界
  - 只加日志告警：调用失败仍被掩盖，验收第二条不满足
- scope: acp-bridge.py 入口、acp_bridge_v2.py 错误传播、session 元数据、日志/指标、契约测试
- risk: 低——保持 legacy 兼容，仅增可观测性与错误暴露
