# PRD: doing 认领按 session 判归属

- issue_id: I-20261209T060938Z-A

## Goal

`release-doing` 具备 session 归属校验（防抢）+ 人类授权接管（takeover），doing 认领/释放判定统一为 session-only。

## 模块

1. **current_session()**：单一 session 身份真源（CODEBUDDY_SESSION_ID / CLAUDE_SESSION_ID）。
2. **release_doing 归属门**：mine 放行摘牌；无记录/异 session 阻塞并给引导。
3. **takeover_local_ownership()**：`--human-authorized --reason` 原子重写记录（from→to+理由），保留平台标签，审计 take over。
4. **doing-abandon 重排**：先判归属再 abandon+release。
5. **测试**：更新既有 release 契约 + 新增 release-session-gate 回归。

## 边界

- session-only 判定；不删对方 branch/worktree/PR；平台读取失败为 debt/unknown；超时回收后置。