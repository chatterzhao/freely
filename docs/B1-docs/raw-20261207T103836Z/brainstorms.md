---
b1_id: B1-20261207T103836Z
phase_state: completed
source_raw: raw-20261207T103836Z
produced_candidate: C-20261207T103836Z-A
created_at: 2026-12-08
---
# B1_IBM: doing 认领检查与写入解耦
## 0. 设计意图审计
关键词广搜 + 多文档交叉：
- claim-doing / release-doing / doing-status / doing-handoff / doing-abandon：platform-adapter.py:1140/1191（写入口）。
- wt-create:426（名义检查、实际占坑）；wt-close:133（释放）。
- 设计裁决：raw-20261205T084654Z（平台 doing 足够）、raw-20261206T003924Z（doing 无法区分 self/other，用恢复命令而非伪造识别）。
- session 身份：CODEBUDDY_SESSION_ID / CLAUDE_SESSION_ID 环境变量（可靠、真实存在）。
真源层级：CONSTITUTION（只读不写、不可绕过门禁）；raw issue 期望交付 1-4；platform-adapter.py 实现。
矛盾：缺只读查询，任何“查状态”都调 claim-doing 产生占坑副作用；无本地归属/交接；wt-create 被迫用写命令检查。
## 0.1 四问
Q1 治理机制（认领生命周期）；Q2 与 claim/release 共享平台写路径，本地归属是新增的同机辅助；Q3 与既有裁决无冲突（平台 doing 仍是跨设备真源，本地记录只辅助）；Q4 不引入云真源、不绕过平台门禁。
## Decision: 四项交付全做
1. doing-status 只读层（复用 read_local_platform_ids + fetch_issue 直查，零写）。
2. 本地归属记录 .freely/doing-claims/<key>.json（session/agent/device/time/worktree）+ 审计 jsonl。
3. doing-handoff / doing-abandon + wt-close 收口清本地；平台 doing 不变（handoff）/ 摘除（abandon）。
4. wt-create 改用 wt-claim-decision（先只读后写），CI 断言禁止检查语境调 claim-doing。
session 身份取 CODEBUDDY_SESSION_ID/CLAUDE_SESSION_ID，不猜测。
## Candidate
- candidate_id: C-20261207T103836Z-A
- status: promoted
- milestone: M-20261207T103836Z-A
