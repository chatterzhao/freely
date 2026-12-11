---
schema_version: '1'
raw_id: raw-20261211T014924Z
kind: candidates
phase_state: completed
---

# Candidates

## C-20261211T014924Z-A: pr-merge-push-race run 保留 `--` 后 argv 边界

- candidate_format_version: v2
- title: 让 `freely pr-merge-push-race run --worktree <wt> -- <cmd...>` 正确保真 argv，不再挂起
- status: promoted
- design_verdict: bug（帮助声明正确，实现 argv 拼接偏离）
- anchor_refs:
  - bin/pr-merge-push-race 帮助行（`Usage: ... | -- <cmd...>`）
  - bin/pr-merge-push-race:77（`--` 分支 `command="$*"`）
  - docs/system/workspace/scripts/quality/test-evidence.py（machine-evidence 签名契约）
  - docs/B1-docs/raw-20261211T014924Z/issue.md（复现与期望）
- decision_reason: 按帮助保真 argv 不降级能力；`%q` 重建为 bash 内建，改动集中；evidence 契约不变
- next_action: B2 物化 I-20261211T014924Z-A；pre-tests 覆盖复合命令/含空格参数/`--command` 优先；dev 实现转义重建；test-pre-merge 全绿后 PR
- revisit_trigger: 若发现其他命令的 `--` 转发同类丢失，另开 issue，不混入本 raw
- acceptance_criteria:
  - `-- bash -c 'cmd1 && cmd2'` 不再挂起，真实执行并以真实 rc 写入 evidence
  - 含空格参数（如 `-- echo 'a b'`）作为单个 argv 保留
  - `--command` 仍优先，`--` 后参数不再扁平化
  - machine-evidence 字段与签名契约不变
  - 新增 RED 测试在修复前失败、修复后通过
  - `freely check-cross-platform` 通过
- promotion_gate: B1 继续、无覆盖者、字段齐全、acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 逐行比对 CLI 帮助、`cmd_run` 拼接点与 evidence 签名契约，确认实现偏差；平台仅本 raw 命中该 claim
  - verdict: pass
- promoted_issue_id: I-20261211T014924Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/merge-guard/raw-20261211T014924Z/issues/I-20261211T014924Z-A.md
- milestone: M-20261211T014924Z-A
- session_refs: []
