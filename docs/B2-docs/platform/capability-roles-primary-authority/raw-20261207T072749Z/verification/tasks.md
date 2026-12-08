# Tasks: I-20261207T072749Z-A

- [x] A1 新增 `sync/platform_roles.py`（opt-in 解析 + 未知角色 diagnostic）
- [x] A2 `raw_reconciliation.reconcile()` 角色分支（primary 事实、intake debt、pending_migration、legacy 不变）
- [x] A3 `platform-adapter.search_raw_issue()` 非 dict → unknown
- [x] A4 `claim_doing` / `release_doing` 只走主仓
- [x] A5 `pr_lifecycle.aggregate_results()` 角色参数 + `guarded_pr_update` 代码分发只走主仓
- [x] A6 `raw-reconciliation-gate.py` 接线角色解析 + 配置错误 fail-closed
- [x] A7 RED→GREEN：`test-platform-capability-roles.py` 55 ok / 0 failed（含 issue 写路径、写失败可检测、shell 源码守卫）
- [x] A7b issue 写按角色：create 只写 primary；update/close 对已存在 intake 副本 best-effort；`_close_exit_code` 忽略 best_effort 债务
- [x] A9a `lib-platform.sh:_gh_update` 不再吞错误（源码级守卫 AT-011；Git Bash 全路径可用，运行时验证见 test-pre-merge 全量 CI）
- [x] A8 代码完成：新增 `runtime/platform-roles.sh`；pr-merge-guarded 的 develop/源分支推送改为按角色解析代码远端，并新增 CI best-effort 分支推送通道（AT-012 静态守卫；Git Bash 全路径可用，运行时验证见 test-pre-merge 全量 CI）
- [x] A9b 代码完成：wt-close 的权威远端改为 `freely_platform_primary`（legacy 回退 github），其他平台同步仅在未配置角色时执行（AT-013 静态守卫；Git Bash 全路径可用，运行时验证见 test-pre-merge 全量 CI）
- [x] A10a CI 角色分支推送通道已接入 pr-merge-guarded（best-effort，失败记 debt）；ci_required=1 的 check-run 等待策略仍未实现（需 gh API + bash 验证）
- [ ] A10b `FREELY_CI_REQUIRED=1` check-run 等待策略（未实现；本机 dogfood required=0，不影响本 lane 验收）
- [ ] A11 平台正文已同步（对账门禁 allow）；PR/review 走 guarded 命令，pr-merge/wt-close 待 team-lead 放行后执行
