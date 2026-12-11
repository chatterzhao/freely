---
candidate_id: C-20261211T100443Z-A
status: promoted
source_raw: raw-20261211T100443Z
created_at: 2026-12-11
milestone: M-20261211T100443Z-A
---

## C-20261211T100443Z-A: ACP 握手 fail-closed 与能力声明诚实化

- candidate_format_version: v2
- title: acp-bridge 握手硬超时清场 + harness-status 对不支持握手的工具降级 + owner-lane 交接记录
- status: promoted
- design_verdict: 实现未完成（声明层声称支持 acp、实现层握手不可达且失败路径不清场）
- anchor_refs:
  - brainstorms.md §0 `tool-registry.toml:272/323`（opencode 声明 acp=fresh,resume）
  - brainstorms.md §0 `harness_status.py:224`（satisfies=True|native）
  - brainstorms.md §0 `acp-bridge.py:16/225-257/474-535`（握手与 fallback 语义）
  - brainstorms.md §0 `pr-review-guarded:411-415`（owner lane 已有语义）
- decision_reason: Option B——运行时 fail-closed + 声明降级 + 交接记录，满足 raw 三条期望且符合小任务 token 约束；Option A（适配真实握手）协议漂移风险高。
- next_action: B2 物化 I-* issue + pre-tests，RED 复现挂起，DEV 实现，GREEN，PR 生命周期。
- revisit_trigger: opencode/hwcloud 后续提供稳定 ACP initialize 协议且 dogfood 验证通过时，可升级 handshake_supported=true。
- acceptance_criteria:
  - 握手超时（默认 15s，env FREELY_ACP_HANDSHAKE_TIMEOUT 可配）→ fail-closed，进程/后代被回收，pid 文件与 socket 被清理，输出 `ACP_HANDSHAKE_FAILED` 诊断码。
  - harness-status 对 opencode/hwdevspace 报 `satisfied=false` 且 reason 指向 acp handshake unsupported；对支持握手的二进制不再误报降级。
  - 切换 owner lane 时写入结构化交接记录（to=owner_lane、reason、at、base_tool）。
  - RED→GREEN 回归测试可复现原挂起并在修复后通过。
- promotion_gate: 单测能复现原挂起（RED）且修复后 GREEN；harness-status 降级断言通过；无孤儿进程与残留 pid/socket。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 广搜确认根因在「声明与实现不一致 + 失败路径不清场」，无覆盖者，按 Option B 收敛。
  - verdict: pass
- promoted_issue_id: I-20261211T100443Z-A
- promoted_issue_path: docs/B2-docs/runtime/acp-bridge-handshake-failclosed/raw-20261211T100443Z/issues/I-20261211T100443Z-A.md
- milestone: M-20261211T100443Z-A
- session_refs: []
