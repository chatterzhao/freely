# Candidates

## C-20261210T130754Z-A: wt-create 认领前先校验 develop 干净

- candidate_format_version: v2
- title: 在 doing 认领前增加只读 dirty 预检，避免失败留下悬挂认领
- status: promoted
- design_verdict: bug（流程编排把写操作放在可能失败的前置检查之前）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/wt-create:414（doing 认领块）
  - docs/system/workspace/scripts/worktree/wt-create:1073（develop dirty 检查）
  - docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py:118（release-doing 契约）
  - docs/B1-docs/raw-20261210T130754Z/issue.md（复现与期望）
- decision_reason: 用最小的只读前置检查消除「先认领后失败」因果链；adapter 契约不变，错误文案保持一致
- next_action: B2 物化 I-20261210T130754Z-A；pre-tests 覆盖「develop dirty → wt-create 在认领前退出且 doing 为 false」；dev 在认领块前增加预检；test-pre-merge 全绿后提 PR
- revisit_trigger: 若预检与后续 develop 同步检查产生语义重复或误判，回 B1 重评；若发现其他失败路径同样留认领，另开 issue 承接
- acceptance_criteria:
  - 以 checkout 在 develop 且存在未提交改动的主工位运行 wt-create，在认领发生前退出，退出码非 0
  - 退出后 `freely doing-status <key>` 在 github 与 gitee 上 doing 均为 false，且本地无 doing 归属记录
  - 干净 develop 上 wt-create 行为不变（仍正常认领并创建工位）
  - 原有 `test-wt-create-claim-exit` 等认领相关测试全部通过
  - 新增 RED 测试在修复前失败、修复后通过
- promotion_gate: B1 判定继续且无覆盖者；candidate 字段齐全；acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 直接比对 wt-create 中认领块（414）与 dirty 检查（1073）的行序，并用前一轮真实复现证据（认领成功但 dirty 中止、需手工 release-doing）确认根因
  - verdict: pass
- promoted_issue_id: I-20261210T130754Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/wt-create/raw-20261210T130754Z/issues/I-20261210T130754Z-A.md
- milestone: M-20261210T130754Z-A
- session_refs: []
