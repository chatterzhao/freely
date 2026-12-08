---
candidate_id: C-20261208T080623Z-A
status: promoted
source_raw: raw-20261208T080623Z
created_at: 2026-12-08
milestone: M-20261208T080623Z-A
---
## C-20261208T080623Z-A: issue-sync 更新路径 preserve doing 标签

- candidate_format_version: v2
- title: gitee update 标签整组替换前 preserve `doing`（--preserve-doing）
- milestone: M-20261208T080623Z-A
- status: promoted
- design_verdict: bug（issue-sync 写路径 vs add_label preserve 语义不一致）
- anchor_refs: issue_create_contract.py:84 labels_for 不含 doing, lib-platform.sh:103 _gitee_update 整组写, gitee-issue.py:248 PATCH labels 替换, platform-adapter.py:933-941 GiteeHandler._current_labels/add_label preserve 范式
- decision_reason: 修复主因（任何 update/batch 静默抹 doing），精准且与 add_label 语义一致；CAS/租约/对账自愈为后续 candidate。
- next_action: B2 物化 I-*（platform/doing-claim-lifecycle）→ RED→dev→GREEN→PR。
- revisit_trigger: doing 标签生命周期或 Gitee 标签 API 语义变更时。
- non_goals: 不实现并发 CAS/fencing（C-B）；不实现对账自愈（C-B）；不引入租约 TTL（C-C，needs_research）；不改 add_label/remove_label 语义。
- acceptance_criteria:
  - AC-1: issue-sync update/batch 对已带 doing 的 Gitee issue 不缺省丢失 doing。
  - AC-2: remove_label 仍能摘掉 doing（不被 preserve 逻辑误拦）。
  - AC-3: 新增回归测试钉住 preserve 纯函数行为与 _gitee_update 传 flag。
  - AC-4: bin/test-all --ci 回归绿。
- promotion_gate: B1 自审通过；边界与 raw「期望」item#1 一致，item#2/#3/#4 显式拆分为后续 candidate。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 主因确凿（labels_for 不含 doing + PATCH 整组替换），preserve 修复对齐 add_label 语义，拆分合理。
- promoted_issue_id: I-20261208T080623Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T080623Z/issues/I-20261208T080623Z-A.md
- milestone: M-20261208T080623Z-A
- session_refs:
  - tool: deepseek-harness
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker