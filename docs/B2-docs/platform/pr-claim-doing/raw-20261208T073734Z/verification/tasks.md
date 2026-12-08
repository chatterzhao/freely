# Tasks: I-20261208T073734Z-A
- issue_id: I-20261208T073734Z-A
## S1 RED
- [x] T1 写 test-pr-create-with-claim.py 确认三态/参数未实现 RED
## S2 实现
- [x] T2 Gitee create_pr 透传 labels + 生命周期参数
- [x] T3 GitHub create → add_label(doing) + 二次查询（pr_labels）
- [x] T4 新增 pr_create_with_claim 三态
## S3 GREEN
- [x] T5 单元测试绿 + 既有 merge-lock-queue 回归