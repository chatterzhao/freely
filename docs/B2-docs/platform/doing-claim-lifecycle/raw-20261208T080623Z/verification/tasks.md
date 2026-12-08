# Tasks: I-20261208T080623Z-A preserve doing 标签

- owner_issue: I-20261208T080623Z-A
- raw: raw-20261208T080623Z

## 任务分解

1. [T1] `gitee-issue.py` 加 `preserve_doing` 纯函数 + `--preserve-doing` flag + `cmd_update` 接线
   - owner: I-20261208T080623Z-A
   - 关联: AT-001, AT-002
2. [T2] `lib-platform.sh:_gitee_update` 传 `--preserve-doing`
   - owner: I-20261208T080623Z-A
   - 关联: AT-003
3. [T3] 新增回归测试 `test-gitee-update-preserve-doing.py` + 接入 bin/test-all
   - owner: I-20261208T080623Z-A
   - 关联: AT-003
4. [T4] milestones committed_issues + 复用平台 story（doing-claim-lifecycle）
   - owner: I-20261208T080623Z-A