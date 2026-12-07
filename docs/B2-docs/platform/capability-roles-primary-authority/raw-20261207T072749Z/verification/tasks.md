# Tasks: I-20261207T072749Z-A

- [x] A1 新增 `sync/platform_roles.py`（opt-in 解析 + 未知角色 diagnostic）
- [x] A2 `raw_reconciliation.reconcile()` 角色分支（primary 事实、intake debt、pending_migration、legacy 不变）
- [x] A3 `platform-adapter.search_raw_issue()` 非 dict → unknown
- [x] A4 `claim_doing` / `release_doing` 只走主仓
- [x] A5 `pr_lifecycle.aggregate_results()` 角色参数 + `guarded_pr_update` 代码分发只走主仓
- [x] A6 `raw-reconciliation-gate.py` 接线角色解析 + 配置错误 fail-closed
- [x] A7 RED→GREEN：`test-platform-capability-roles.py` 54 ok / 0 failed（含 issue 写路径、写失败可检测、shell 源码守卫）
- [x] A7b issue 写按角色：create 只写 primary；update/close 对已存在 intake 副本 best-effort；`_close_exit_code` 忽略 best_effort 债务
- [x] A9a `lib-platform.sh:_gh_update` 不再吞错误（源码级守卫 AT-011；运行时验证待 bash 环境）
- [x] A8 代码完成：新增 `runtime/platform-roles.sh`；pr-merge-guarded 的 develop/源分支推送改为按角色解析代码远端，并新增 CI best-effort 分支推送通道（AT-012 静态守卫；运行时验证待 bash 环境）
- [x] A9b 代码完成：wt-close 的权威远端改为 `freely_platform_primary`（legacy 回退 github），其他平台同步仅在未配置角色时执行（AT-013 静态守卫；运行时验证待 bash 环境）
- [x] A10a CI 角色分支推送通道已接入 pr-merge-guarded（best-effort，失败记 debt）；ci_required=1 的 check-run 等待策略仍未实现（需 gh API + bash 验证）
- [ ] A10b `FREELY_CI_REQUIRED=1` check-run 等待策略（待 bash 环境）
- [ ] A11 平台正文同步（须用 `freely feedback edit` 以保留 frontmatter/workflow_kind；本机无 bash）+ PR/review/merge/wt-close
