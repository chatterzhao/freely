# Tasks: I-20261208T045902Z-A
- issue_id: I-20261208T045902Z-A
## S1 RED
- [x] T1 写 t-issue-sync-id-resolve-01.sh 并确认裸 key 解析 RED
## S2 实现
- [x] T2 `_issue_file_for` 增加 raw- 前缀回退
- [x] T3 cmd-promote/cmd-promote-finalize 改用 `_issue_file_for`
## S3 GREEN
- [x] T4 单元测试绿 + issue-sync 守卫回归不破
