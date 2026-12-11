# PRD: wt-close 平台真相优先的收口门禁

- issue_id: I-20261210T133540Z-A
- source_raw: raw-20261210T133540Z

## Goal

已合并工位因本地 `issue.md` 的 `platform_state=open` 缓存滞后而无法 `wt-close`。把收口门禁的判据从「本地字段」改为「平台真相」：本地 open 时先对账平台，平台确已全 closed 就放行；平台仍有 OPEN 或不可读则继续 fail-closed。

## 实现方案

1. 新增 `docs/system/workspace/scripts/worktree/wt-close-platform-truth.sh`：
   - `wt_close_platform_truth_decision <local_state> <replica_rc>`
   - local=closed → 0（沿用原分支的对账）
   - local=open + rc=0 → 0（平台真相：已关闭）
   - local=open + rc=3/1 → 1（fail-closed）
2. 修改 `docs/system/workspace/scripts/worktree/wt-close` 的 `platform_state != closed` 分支：
   - source 新 helper；调用 `_local_id_open_replicas "$issue_id" raw` 取 rc
   - helper 返回 0 → 打印对账证据、`_release_doing_readonly`、继续收口
   - helper 返回 1 → 保留原 `WT_RAW_OPEN` / `WT_RAW_UNREADABLE` / `WTPLATFORM_MISSING` 文案按 rc 分流
3. dry-run 与真实执行共用该分支（wt-close 原本就是同一段代码，不另加分支）。

## Dev-Loop Handoff

- RED：helper 不存在时单测 source 失败；E2E `wt-close --dry-run` 仍报 WTPLATFORM_MISSING。
- GREEN：单测判定矩阵全通过；E2E dry-run 打印平台对账证据并通过 gate。
- 回归：本地 closed 分支、平台 rc=3/rc=1 的拒绝行为不变。
- 门禁：`freely check-cross-platform`、`bin/test-all` 通过。
