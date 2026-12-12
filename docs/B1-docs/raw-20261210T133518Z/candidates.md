# Candidates

## C-20261210T133518Z-A: 补齐 8 份 command manifest

- candidate_format_version: v2
- title: command manifest 覆盖率恢复 100%
- status: promoted
- decision_reason: AT-001 要求 100% 覆盖，实测 104/112，8 个 bin 命令缺 manifest。
- next_action: B2 物化 I-* → RED → 补 manifest → GREEN → PR 生命周期
- revisit_trigger: 若 AT-001 覆盖率口径被正式修改，需重审。
- acceptance_criteria:
  - contracts/commands/ 下补齐 8 份缺失 manifest
  - coverage() 返回 manifest_count==total、percent==100%、missing==[]
  - test-command-manifest.py 3/3 OK
- promotion_gate: B1 判定继续；coverage 实测缺失 8 项；无覆盖者。
- design_verdict: bug（契约缺件）
- anchor_refs:
  - docs/system/workspace/scripts/tests/test-command-manifest.py
  - docs/system/workspace/scripts/commands/command_manifest.py
  - https://github.com/chatterzhao/freely/issues/5344
- promoted_issue_id: I-20261210T133518Z-A
- promoted_issue_path: docs/B2-docs/tooling/command-manifest/raw-20261210T133518Z/issues/I-20261210T133518Z-A.md
- milestone: M-20261210T133518Z-A
- session_refs: []
