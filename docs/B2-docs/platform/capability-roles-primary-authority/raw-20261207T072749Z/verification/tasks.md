# Tasks: I-20261207T072749Z-A

- [x] A1 新增 `sync/platform_roles.py`（opt-in 解析 + 未知角色 diagnostic）
- [x] A2 `raw_reconciliation.reconcile()` 角色分支（primary 事实、intake debt、pending_migration、legacy 不变）
- [x] A3 `platform-adapter.search_raw_issue()` 非 dict → unknown
- [x] A4 `claim_doing` / `release_doing` 只走主仓
- [x] A5 `pr_lifecycle.aggregate_results()` 角色参数 + `guarded_pr_update` 代码分发只走主仓
- [x] A6 `raw-reconciliation-gate.py` 接线角色解析 + 配置错误 fail-closed
- [x] A7 RED→GREEN：`test-platform-capability-roles.py` 31 ok / 0 failed
- [ ] A8 shell 侧：pr-merge-guarded 去 all-remotes 循环与硬编码远端名（待 bash 环境）
- [ ] A9 shell 侧：wt-close 去 github 权威假设；lib-platform.sh 写失败可检测（待 bash 环境）
- [ ] A10 CI 角色分支推送与 ci_required 等待策略（待 bash 环境）
- [ ] A11 平台正文同步（freely feedback edit，须在工位内执行）+ PR/review/merge/wt-close
