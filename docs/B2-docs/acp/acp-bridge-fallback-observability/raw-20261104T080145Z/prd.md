# PRD: ACP bridge 实现标识与 fallback 失败暴露

## Goal
消除 ACP bridge 双实现 fallback 对真实缺陷的掩盖，使实现路径可观测、调用失败可暴露。

## Non-Goals
不移除 legacy；不强迫切 SDK；不放宽门禁；不删历史 merge commit。

## Approach
入口显式记录 acp_impl；区分"不可用"与"调用失败"；fallback 结构化告警 + 指标；双实现契约测试。

## Dev-Loop Handoff
- pre-tests: verification/pre-tests.md（4 条 AT，RED→GREEN）
- 实现边界: docs/system/workspace/scripts/runtime/acp-bridge.py + acp_bridge_v2.py
- 验收: AT-001..004 全绿 + guarded merge receipts
