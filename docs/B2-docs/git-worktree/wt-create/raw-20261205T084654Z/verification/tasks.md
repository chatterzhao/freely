# Tasks: wt-create doing 标签认领
- issue_id: I-20261205T084654Z-A

## Implementation
- [x] platform-adapter.py: `PlatformHandler` ABC 增加 `add_label`/`remove_label` 默认实现
- [x] GitHubHandler: `add_label`（`gh issue edit --add-label` + REST POST labels）/`remove_label`（REST DELETE）
- [x] GiteeHandler: `_current_labels` + `add_label`/`remove_label`（复用 `gitee-issue.py get/update --labels`）
- [x] 模块级 `claim_doing` / `release_doing`
- [x] CLI `claim-doing` / `release-doing`
- [x] wt-create: 全新创建前认领检查 + AI 可读失败提示
- [x] wt-close: `_release_doing_readonly` + 三处关闭成功点释放

## Verification
- [x] AT-001（4 项）RED→GREEN
- [x] 真实平台双向验证（Gitee IL0NEM / GitHub #4843：acquire / claimed / release）
- [x] 登记 `bin/test-all` CORE + CI_CORE

## Documentation
- [x] B1 brainstorms.md §0 + candidates.md
- [x] B2 prd.md + issues/I-* + pre-tests.md + tasks.md
- [x] code-reviews 产物
