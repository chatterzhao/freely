---
candidate_id: C-20261210T082432Z-A
status: dropped
source_raw: raw-20261210T082432Z
created_at: 2026-12-11
milestone: M-20261210T082432Z-A
---

# Candidates

## C-20261210T082432Z-A: AF_UNIX RPC 无 Windows 回退（复盘后 dropped）

- candidate_format_version: v2
- title: AF_UNIX RPC 无 Windows 回退（raw-20261201T084708Z 明确延后的 non-goal）
- status: dropped
- design_verdict: 设计正确（Windows 支持范围尚未定义）+ 重复立项——AF_UNIX 不可用是已知设计约束，契约缺口由 #5270 承接（与 brainstorms.md §0 一致）
- anchor_refs:
  - `docs/B1-docs/raw-20261201T084708Z/issue.md:61`「原生 Windows CPython 不提供 socket.AF_UNIX」+ `candidates.md:19-20`「AF_UNIX 需 daemon 端配套 TCP，独立 issue」
  - `docs/B1-docs/raw-20261208T152209Z/issue.md`（GH #5118）init WARN 重复
  - `docs/B1-docs/raw-20261210T082815Z/issue.md`（GH #5270）CP-009 / /tmp 字面量 / 门禁 owner
  - `docs/system/workspace/scripts/runtime/a2a/a2a_server.py:384-394` 已实现 `--listen-mode unix|tcp|both`
- decision_reason: 本 raw 以「新发现」提交，复盘证实核心是 known-and-deferred non_goal（#4798）、init WARN 是 #5118 重复、唯一新增证据（契约/门禁）由 #5270 承接；三部分均有覆盖者，无独立未覆盖 owner，符合 B1 dropped 举证责任。
- next_action: 无需实现。契约/门禁在 #5270 推进；本 raw 用 `freely comment` 把覆盖者证据镜像双平台后关闭。
- revisit_trigger: 仅当 #4798 的 non_goal 被正式推翻且 #5270 未承接传输回退时，才重新立独立 B1；否则不再重启本 raw。
- acceptance_criteria:
  - brainstorms.md 含 §0（关键词广搜 + 三类分层 + 矛盾清单 + 二元决策）与 §0.1 四问
  - 覆盖者证据可逐字命中 #4798 / #5118 / #5270
  - 研究结论以双平台 comment 持久化，工位删除后仍可检索
- promotion_gate: 不适用（dropped）
- open_questions: []
- acceptance_reviews:
  - reviewer: codebuddy-agent
  - mode: self-review
  - summary: 复核 B0 广搜、平台 open issue 治理、覆盖者证据与 dropped 举证责任；确认三部分诉求均被覆盖且无 I-* owner，dropped 合法。
  - verdict: pass
- promoted_issue_id: N/A（dropped）
- promoted_issue_path: N/A（dropped）
- milestone: M-20261210T082432Z-A
- session_refs:
  - tool: codebuddy-cli
  - session_id: unavailable://session-not-exposed
  - jsonl_path: unavailable://session-not-exposed
  - role: worker
