---
candidate_id: C-20261211T142309Z-A
status: promoted
source_raw: raw-20261211T142309Z
created_at: 2026-12-11
milestone: M-20261211T142309Z-A
---

## C-20261211T142309Z-A: 合并门禁平台角色中立化

- candidate_format_version: v2
- title: pr-merge-guarded sync 检查用 primary remote；raw closeout PR 检查用 pr_open_check
- status: promoted
- design_verdict: 实现未完成（B1 §0 判定）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/pr-merge-guarded（Local↔Remote sync 段原硬编码 github）
  - docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py:_open_pr_to_develop（原只跑 gh pr list）
  - docs/system/workspace/scripts/runtime/platform-roles.sh:freely_platform_primary
  - docs/system/workspace/scripts/sync/platform-adapter.py:pr_open_check
- decision_reason: 既有 platform-roles/adapter 能力未被两处 gate 使用；复用即可，不新增真源。
- next_action: B2 物化 I-20261211T142309Z-A；RED 测试覆盖两处硬编码；dev 改为平台中立调用。
- revisit_trigger: 若 platform-roles 语义变更或 pr_open_check 契约变化。
- acceptance_criteria:
  - pr-merge-guarded sync 检查解析 primary remote（gitee 配置下为 origin），不再硬编码 github
  - raw_closeout_gate 通过 platform-adapter pr_open_check 判定 open PR（gitee PR 可见）
  - 新增 RED 测试改前失败、改后 GREEN；既有 closeout/deadlock 测试不回归
- promotion_gate: RED→GREEN 全部通过
- open_questions: []
- acceptance_reviews:
  - reviewer: worker-self-review
  - mode: fresh-process
  - summary: 对照 B1 §0 与既有 adapter 能力，确认两处 gate 为平台硬编码且可就地修复
  - verdict: pass
- promoted_issue_id: I-20261211T142309Z-A
- promoted_issue_path: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/issues/I-20261211T142309Z-A.md
- milestone: M-20261211T142309Z-A
- session_refs: []
