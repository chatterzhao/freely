# Tasks: 仓库平台角色落地收敛 umbrella（raw-20261212T045433Z）

- milestone: M-20261212T045433Z-A
- owner_issues: I-20261212T045433Z-A / -B / -C / -D
- 顺序: I-A →（I-B ∥ I-C）→ I-D
- 来源: `prd.md` Decomposition Tree / Execution Slices；`docs/B1-docs/raw-20261212T045433Z/candidates.md`

## I-20261212T045433Z-A — §A 解析入口去重 + 平台清单配置化 + 配置键完整 + fail-closed

- [x] A1 RED：写源码级扫描测试（全仓唯一 config→roles 合并实现；逻辑层无 github/gitee 字面量），确认失败。
- [x] A2 RED：写 fail-closed 单元测试（声明 primary 但解析失败 / 不在 configured 集合时报错；未声明时 legacy 不变），确认失败。
- [x] A3 将 config→roles 合并收敛到单一 helper（`platform-adapter.role_env_with_config()` 或抽出的等价模块），`raw-reconciliation-gate.py` 不再内联第二份。
- [x] A4 shell 侧（`runtime/platform-roles.sh`、`worktree/pr-merge-guarded` 就地 grep）改为经同一入口取角色，不自行解析配置。
- [x] A5 删除 `task-lifecycle-scan.py` 的 issue id 形状平台推断与硬编码远端探测；平台探测改读 handler 注册表 / 配置。
- [x] A6 平台清单只在 handler 注册表实现：`detected_git_remote_platforms`、`lib/common.sh`、credentials 默认值、`issue-adopt`、`meta_scaffold` 默认 primary、`credentials-setup`、`discussion_events` 去字面量。
- [x] A7 `freely init` 角色 upsert 覆盖 `FREELY_CI_PLATFORM` / `FREELY_CI_REQUIRED`（现状只写 primary/intake）。
- [x] A8 实现 fail-closed 校验：配置声明 primary 但解析失败或不在 configured 集合时报错；未声明角色保持 legacy。
- [x] A9 定义 raw frontmatter `primary_platform` / `channel` 与配置角色冲突时的判定（IL1YL4 残留）。
- [x] A10 加源码级守卫测试并跑 GREEN；用不导出角色 env 的真实命令链路回归 legacy 行为不变。
- [x] A11 写 code-review + Implementation Decision Note，提交 dev 工位 commit。

## I-20261212T045433Z-B — §B adapter 写/读路径角色化 + claim 集合一致

- [x] B1 RED：写写路径 target resolver 测试（intake 零 create / 零 PR / 零 claim / 零 push），确认失败。
- [x] B2 RED：写读路径 primary-first 测试（search/discover/resolve/pull 默认 preferred=primary；assignee 只写主仓），确认失败。
- [x] B3 RED：写 PR 门禁事实判定测试（find_prs_by_raw_key / pr_open_check 不接受 intake 作满足），确认失败。
- [x] B4 RED：写 claim/status/release 同集合测试（doing_status holders 与 _claim_platforms 一致；wt_claim_decision 不被 intake doing 阻塞），确认失败。
- [x] B5 引入单一写 target resolver，改造 create_pr / pr_create_with_claim / add_comment / close_dropped / close_issue_by_raw_key / close_local_id/_close_from_truth / close_local_ids / create_discussion / close_discussion / _comment_via_local_issue / delete_comment / set_assignee / check_and_claim_assignee。
- [x] B6 CLI `issue-write-one` 不得按平台名绕过角色过滤；intake 仅对已存在副本 best-effort 镜像，失败记 debt，永不硬失败。
- [x] B7 读路径 primary-first：`search_raw_issue` / `discover_raw_replicas` / `_resolve_issue_state` / `pull_raw_issue` 默认 preferred=primary；intake 降级显式 + receipt / debt；primary 不可读仍 fail-closed。
- [x] B8 `find_prs_by_raw_key` / `pr_open_check`：intake 结果只作观测/回退提示，不作 PR 门禁或跨平台重复判定事实（IL292B / IL1ZCB）。
- [x] B9 `doing_status` holders 与 `_claim_platforms` 同集合；`wt_claim_decision` 可判定的阻塞源必须有可释放路径（IL259A）；纯 intake 副本缺副本不成为编辑阻塞（IL28NH）。
- [x] B10 跑真实链路回归 GREEN（intake 零 create / 零 PR / 零 claim / 零事实判定），确认 legacy 不变。
- [x] B11 写 code-review + IDN，提交 dev commit。

## I-20261212T045433Z-C — §C 平台 I/O 收敛到 adapter + 角色接线

- [x] C1 RED：写 adapter 外直连扫描测试（`gh issue` / `gh api` / `gh pr` / `gitee-issue.py` / 裸 `git push` 在 adapter 外零命中，白名单除外），确认失败。
- [x] C2 RED：写角色感知 create 测试（intake 无副本时 `issue-sync create` 不新建），确认失败。
- [x] C3 `bin/issue-sync` 家族停直连：`cmd-close.sh` 的 `gh issue list`、`lib-platform.sh` 的 `gh repo view` 与 `gitee-issue.py`、`bin/issue-sync` 仓库判定改读配置角色。
- [x] C4 `cmd-create.sh` 不得在 intake 新建；`raw-issue-pull` 的无条件 `issue-sync create` 改角色感知。
- [x] C5 `issue-sync-batch.py` 硬编码 `primary_platform: github`、`issue-sync-bootstrap` 的 `issue-write-one github delete` 收敛到角色。
- [x] C6 adapter 外直连点清零：`bin/gitee-issue`、`runtime/freely` 崩溃上报、`pr-merge-guarded` / `pr-review-guarded` 的 gh 调用改走 adapter。
- [x] C7 `wt-close` 远端分支删除只在角色允许的远端；legacy `git push origin develop:develop` 按角色收敛。
- [x] C8 `.githooks/bin/{gh,git}` shim：可移植路径 + 拦截清单覆盖 `gh issue create/comment/list`、`gh api`、`gh pr list`，文案改角色语义；交叉平台 gate 通过。
- [x] C9 跑代码分发回归 GREEN（intake 零代码写入 / 零分支删除），保留 guarded_pr_update primary-only 守卫。
- [x] C10 写 code-review + IDN，提交 dev commit。

## I-20261212T045433Z-D — §D CI 角色行为

- [x] D1 RED：写 adapter ci 角色消费者测试（按配置平台查 check-run），确认失败。
- [x] D2 RED：写 `ci_required=0/1` 双取值测试（1 等待 check-run 成功才放行；0 只留证据/待办），确认失败。
- [x] D3 adapter 增加 ci 角色消费者，按配置平台查 check-run（`list_ci_checks` 接线）。
- [x] D4 `ci_required=1` 定义等待上限与失败降级；`ci_required=0` 只留证据/待办；未配置时行为不变。
- [x] D5 pr-merge CI 判定改走 adapter，替换 `pr-merge-guarded` 硬编码 `gh api check-runs`。
- [x] D6 与 §A3 配置键接线，验证 `.freely/config.toml` 当前无 CI 键时 legacy 行为不变。
- [x] D7 跑 `ci_required=0/1` 两条路径 GREEN，留可复跑证据。
- [x] D8 写 code-review + IDN，提交 dev commit。

## 治理与收口（跨分片）

- [x] G1 B2 产物一致性自检：I-* phase_state、pre-tests.md adequacy v2、tasks.md、IDN、milestones.md committed_issues、epics-map.svg（记录见 `verification/b2-consistency-selfcheck.md`）。
- [ ] G2 每片 GREEN 后 `freely pr-create-guarded` → `freely pr-review-guarded` → `freely pr-merge-guarded develop <branch>`。
- [ ] G3 absorbed 清单 13 条在 I-* 物化后由 `freely issue-sync promote-finalize` 逐个收口，不提前、不用 `wt-close --platform-only`。
- [ ] G4 `freely wt-close --raw-key 20261212T045433Z` 收口 dev + test 工位。
