# Candidates

## C-20261212T071022Z-A: 空字段占位解析

- candidate_format_version: v2
- title: wt-adopt-pr 空 head_clone_url 字段解析修复
- status: promoted
- decision_reason: 连续 tab 被 bash read 折叠，base_ref 左移导致同仓 PR 无法 adopt。
- next_action: B2 物化 I-* → RED → 实现 → GREEN → PR 生命周期
- revisit_trigger: 若改用 JSON 直接解析，需重审。
- acceptance_criteria:
  - 空字段输出 __FREELY_EMPTY__ 占位
  - bash 读取后还原为空串
  - stub adapter 跑真实 wt-adopt-pr 不再报 integration-lane 错误
- promotion_gate: B1 判定继续；真实复现；无覆盖者。
- design_verdict: bug（解析口径）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/wt-adopt-pr:84
  - https://gitee.com/zhaoquan/freely/issues/IL2B6C
- promoted_issue_id: I-20261212T071022Z-A
- promoted_issue_path: docs/B2-docs/worktree/wt-adopt-pr-empty-clone/raw-20261212T071022Z/issues/I-20261212T071022Z-A.md
- milestone: M-20261212T071022Z-A
- session_refs: []
