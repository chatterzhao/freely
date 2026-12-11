# Tasks: I-20261210T133540Z-A

- issue_id: I-20261210T133540Z-A
- pre_tests_path: docs/B2-docs/worktree/closeout-platform-truth/raw-20261210T133540Z/verification/pre-tests.md

## 任务分解

- [x] A1: B1 根因分析 + candidate promote（brainstorms.md / candidates.md / milestones.md）
- [x] A2: B2 设计产物（issue / prd / pre-tests / tasks / IDN）
- [x] A3: RED — 运行 AT-001/AT-002 确认基线失败并留证
- [x] A4: 新增 `wt-close-platform-truth.sh` 纯判定函数
- [x] A5: 修改 `wt-close` platform_state 分支，接入平台对账判定
- [x] A6: GREEN — 在 test-pre-merge 工位同步提交并重跑 AT-001/AT-002 至全绿
- [x] A7: `freely pr-create-guarded` → `pr-review-guarded` → `pr-merge-guarded develop`
- [x] A8: `freely wt-close --raw-key 20261210T133540Z` 收口
