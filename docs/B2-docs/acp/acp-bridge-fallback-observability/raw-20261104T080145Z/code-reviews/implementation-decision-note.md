# Implementation Decision Note — I-20261104T080145Z-A

- issue_id: I-20261104T080145Z-A
- verdict: pass

## Implementation Decision Note
- decision: 入口记录 acp_impl + 错误分类（unavailable→fallback / call_failure→错误码）+ 结构化告警 + 双实现契约测试
- why_this: 根因在 acp-bridge.py 入口只做 SDK import 可用性检查，缺实现标识与失败分类，导致真实缺陷被 fallback 掩盖
- alternatives_considered: 移除 legacy（破坏 FREELY_ACP_USE_SDK=0 兼容）；只加日志告警（不满足"调用失败有错误码"验收）——均否决
- boundary_non_goals: 不移除 legacy；不强迫切 SDK；不放宽门禁；不删历史 merge commit
- residual_risk: 低——保持 legacy 兼容，仅增可观测性与错误暴露；acp_bridge_v2.py 更细粒度错误分类留待后续
