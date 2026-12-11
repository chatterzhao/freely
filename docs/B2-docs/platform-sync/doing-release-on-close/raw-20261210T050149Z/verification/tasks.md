# Tasks — I-20261210T050149Z-A

- owner_issue: I-20261210T050149Z-A
- issue_path: docs/B2-docs/platform-sync/doing-release-on-close/raw-20261210T050149Z/issues/I-20261210T050149Z-A.md

1. RED：编写 test-doing-release-on-close.py，三 AT 在现状下失败。
2. 实现 release_doing(for_close) 授权与全平台释放。
3. Gitee remove_label 404 归一化。
4. close_issue / close_dropped / _close_from_truth 成功路径接入释放并回报 doing_release。
5. raw_lifecycle_effects close-platforms / close-linked 接入释放。
6. GREEN：三 AT 全绿；test-pre-merge 全量验证。
7. pr-create → pr-review → pr-merge → wt-close。
