# Implementation Decision Note — I-20261202T095732Z-A

- issue_id: I-20261202T095732Z-A

## Implementation Decision Note

- decision: 新增独立只读静态门禁脚本，扫描六类已知跨平台反模式；挂到 pre-commit 与 CI 独立 lane，不进入 CI_CORE。
- why_this: 054157Z/060341Z 的 Windows-only 失败都以小时级全量测试为反馈周期；静态前置检查可在 commit/PR 阶段秒级定位，且不改变运行时与测试判据。
- alternatives_considered: 人工 review checklist（不可机检，必回归）；并入 `bin/test-all` CI_CORE（改变 69 成员名单，违反 S8）。
- boundary_non_goals: 不改运行时实现、不改 CI_CORE、不做真机执行验证、不扫描文档正文。
- residual_risk: ①静态规则只覆盖六类已知反模式，未知模式仍要靠运行时门禁兜底；②`--changed-only` 只看变更路径，历史存量违规（全仓扫描发现 4 处：tauri probe 的 mktemp -t×2、unit/run.sh 的 TMPDIR 模板、worktree-common.sh 的 mktemp -t、freely_db_manager.py 的裸 import fcntl）不在本 raw 范围，需另立 raw 清理；③AT-003 的全量 `bin/test-all --ci`（69 ok）未采集——用户取消了 37 分钟全量测试，pre-tests 如实标 pending，本分支不宣称完整 GREEN、不进入合并；④CP-002/CP-006 曾因文件级抑制与 blanket allow 漏报，已在 review F1/F2 修复并补回归样本。
