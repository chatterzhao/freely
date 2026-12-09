---
candidate_id: C-20261209T060938Z-A
status: promoted
source_raw: raw-20261209T060938Z
created_at: 2026-12-09
milestone: M-20261209T060938Z-A
---

## C-20261209T060938Z-A: doing 认领按 session 判归属，release-doing 补校验防抢

- candidate_format_version: v2
- title: doing 认领按 session 判归属，release-doing 补校验 + 人类授权接管
- status: promoted
- design_verdict: 实现不达标（release-doing 缺 session 归属校验 + 无人授权接管入口）
- anchor_refs:
  - `docs/system/workspace/scripts/sync/platform-adapter.py:1769`（release_doing 无条件摘牌）
  - `docs/system/workspace/scripts/sync/platform-adapter.py:1726`（wt_claim_decision 已按 session 判 resume/local_owned）
  - `docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py`（release 旧契约）
  - `docs/system/workspace/scripts/sync/platform-adapter.py:1611`（handoff_local_ownership 审计范式）
- decision_reason: 身份只用 session；release_doing 须判归属（mine 放行摘牌 / 无记录或异 session 阻塞）；`--human-authorized --reason` 走原子 takeover（from→to+理由，保留平台 doing 标签），不删对方 branch/worktree/PR；doing-abandon 先判归属再放行。
- next_action: B2 物化 I-20261209T060938Z-A + prd/pre-tests/tasks/code-review
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - 同 session：release 摘牌放行（local.session == current.session）
  - 无本地记录或 session 不同：release-doing 默认阻塞并打印原因/引导，不摘牌
  - `--human-authorized --reason`：原子 takeover 放行并审计 from→to，不删对方 branch/worktree/PR
  - 平台读取失败：debt/unknown，不伪造
  - 既有测试与此新契约一致（更新 test_release_removes_doing 为「先写 session 匹配记录」）
- promotion_gate: 上述 accept 全绿（RED→GREEN），既有 test-all 回归不破
- open_questions:
  - 超时回收（issue 操作日志 API）留作后续 candidate，本 candidate 不实现
- acceptance_reviews:
  - reviewer: dsh-agent
  - mode: subagent
  - summary: 源码逐行核对 release_doing/claim_doing/wt_claim_decision/handoff 现状与 issue 期望，确认方向为「补归属校验 + takeover」，不改 claim 只读决策语义，无门禁降级。
  - verdict: pass
- promoted_issue_id: I-20261209T060938Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/issues/I-20261209T060938Z-A.md
- milestone: M-20261209T060938Z-A
- session_refs: []