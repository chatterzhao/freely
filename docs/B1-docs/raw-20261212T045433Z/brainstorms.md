---
b1_id: B1-20261212T045433Z
phase_state: completed
source_raw: raw-20261212T045433Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL2ALB
produced_candidate: C-20261212T045433Z-A
created_at: 2026-12-12
---

# B1_IBM: 仓库平台角色落地收敛 umbrella（解析 / adapter / IO 收敛 / CI）

本轮基线：`develop@3a772daac`（工位 `fix/raw-20261212T045433Z-platform-role-convergence`）。
umbrella 立项时的文本基于 `7826625`，其间 `develop` 已前进，**多条立项前提已被他人落地**，本轮先重定界再切分。

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜 + 多文档交叉

| 关键词族 | 检索词 | 主要命中 |
|---|---|---|
| 角色解析 | `FREELY_PRIMARY_PLATFORM` / `FREELY_INTAKE_PLATFORMS` / `resolve_roles` / `role_env_with_config` | `sync/platform_roles.py`、`sync/platform-adapter.py:1665/1715/1761/3009/3095`、`lifecycle/raw-reconciliation-gate.py:133-140`、`runtime/platform-roles.sh:17-29`、`worktree/pr-merge-guarded:26`、`runtime/lib/common.sh:58-70` |
| 平台清单 | `github.com` / `gitee.com` / `configured_platforms` / `_handlers()` | `platform-adapter.py:1688-1703`、`lib/common.sh:43-55`、`runtime/credentials-setup.sh`、`runtime/discussion_events.py:69`、`runtime/task-lifecycle-scan.py:547-550`、`lifecycle/meta_scaffold.py:80,347` |
| 平台 I/O 通道 | `gh issue` / `gh pr` / `gh api` / `gitee-issue.py` / `git push` | `bin/issue-sync.d/cmd-close.sh:78,80`、`lib-platform.sh:8,104,228`、`runtime/freely:23259,23262`、`pr-merge-guarded:433,445,1021,1132`、`pr-review-guarded:168`、`worktree/wt-close:1405-1448,1796-1840`、`bin/gitee-issue`、`.githooks/bin/{gh,git}` |
| 门禁与阻塞 | `raw-reconciliation-gate` / `doing_status` / `wt_claim_decision` / `pr_open_check` / `find_prs_by_raw_key` | `lifecycle/raw-reconciliation-gate.py`、`platform-adapter.py:1938-1975,2024-2050,2967-3010,2999-3020`、`worktree/wt-create:403-410` |
| raw key 锚点 | `20261207T072749Z`（角色模型）/ `20261211T080723Z` / `20261211T144856Z` | `docs/B2-docs/platform/adapter-roles-config-env/raw-20261211T080723Z`（completed）、`docs/B2-docs/platform-sync/pr-plan-intake-role/raw-20261211T144856Z`（completed） |

三类分层：

- 当前生效实现：`platform_roles.resolve_roles()`（纯函数，env 映射）+ `platform-adapter.role_env_with_config()`（config 基线、env 显式覆盖）+ `raw_reconciliation.reconcile(primary_platform, intake_platforms)`（role-based 分支）。
- 历史局部文档：umbrella 立项文本里「角色配置只到达 feedback 路径，其余命令静默退回 legacy」「`guarded_pr_update` 无角色 env 时推所有平台」——**已被 `I-20261211T080723Z-A` 与 `I-20261211T144856Z-A` 覆盖**，只能当背景。
- 当前权威恢复点：`raw-20261207T072749Z` 角色语义（primary / intake / ci）+ `platform-adapter.py` 与 `raw-reconciliation-gate.py` 现状代码。

矛盾清单：

1. **umbrella 立项前提已过期**：立项写「adapter 与 gate 只读 `os.environ`」。HEAD 上 adapter 4 处 `resolve_roles` 全部走 `role_env_with_config()`（:1715/:1761/:3009/:3095），gate 走 config 基线（:133-140）。实测：不导出任何角色 env，`raw-reconciliation-gate --raw-key 20261212T045433Z` 返回 `role_based=true, primary=gitee, intake=[github], decision=allow`。→ §A 必须重定界为「解析入口去重 + 平台清单去硬编码」，不得再按「接 config 真源」立项。
2. **自我纠正 1**：`detect_repo_platform_roles()`（`lib/common.sh:58-70`，从 origin URL 推 primary）不是运行期第二真源。它只在 `freely init`（`runtime/freely:21344-21360`）且 `FREELY_REPO_PLATFORMS` 缺失、未配置 primary 时播种，不覆盖已配置角色。→ 立项文本「5 套实现含 origin-URL 推导」降级为「init 播种路径硬编码平台清单」。
3. **自我纠正 2**：`release_doing(for_close=True)` 扫全部 configured（:2088）是**有意设计**（docstring：清理 intake 镜像上的历史残留），不是 role-blind 缺陷。→ 从 §B2 写路径清单移除。
4. **与既有 issue 方案冲突**：`raw-20261210T135411Z`（IL1ZCB）修复方案第 1 条「PR gate 逐平台检查，任一配置平台存在 OPEN PR 即满足」与角色契约（intake 永不作事实源）直接冲突。→ 以契约为准：PR 门禁事实只取 primary，intake PR 只能作观测。
5. **自我纠正 3**：先前把 `raw-20261211T142713Z`（IL28NH，feedback edit 因 intake 无副本而拒绝编辑）判为「相关但不并入」是错的——它就是「intake 缺副本即成为阻塞事实」，属 §B 读路径/降级语义。→ 改判完全合并。
6. **残留未解**：`raw-20261210T142756Z`（IL1ZGR）的 raw frontmatter 写 `primary_platform: github`，与配置 `primary=gitee` 冲突；角色字段与配置的推导关系仍未定义（IL1YL4 期望项）。

平台 open issue 广搜（`platform-adapter.py search-all "平台角色" primary intake 双平台 config.toml doing`，HEAD 3a772daac）：

- `platforms: {"gitee": "ok", "github": "ok"}`，gitee 命中 20 条 OPEN。
- 可证伪断言（本会话实测）：GitHub 上存在本 raw 的 OPEN 副本 `#5504`（`fetch github 5504` → `state: OPEN`），但同一 `search-all` 对 `RAW-20261212T045433Z` 与「平台角色」关键词在 github 侧**零命中**，且仍报 `github: ok`。→ **intake 搜索的 `ok` 不等于命中**，`unknown` 也不等于无命中；intake 搜索结果永远不能作为事实源或阻塞判据。
- 逐条 doing 状态（`doing-status`，primary=gitee）：无 doing 13 条、gitee doing 3 条（`20261211T142349Z`、`20261211T082157Z`、`20261211T164730Z`）、双平台 doing 1 条（`20261211T073616Z`）；`20261211T160640Z` 与 `20261211T142713Z` 在 github 侧 `degraded`。

二元决策：**继续**（方向：契约一次定界、实现按 §A→（§B ∥ §C）→§D 切分）。不 dropped：角色模型本身正确，缺的是落地覆盖与 I/O 单通道，覆盖者不存在。

### 外部锚点（引用原文）

- 设计文档：`docs/system/workspace/scripts/sync/platform_roles.py`「primary - authoritative for issue facts, claiming, code push, PR, merge」「intake - issue entry only: read + best-effort write, NEVER a fact source」「Roles are **opt-in**. With no ``FREELY_PRIMARY_PLATFORM`` configured, every configured platform stays authoritative」。
- 既有验收测试：`docs/system/workspace/scripts/tests/test-platform-capability-roles.py`「AT-002 reconcile(): intake read failure is unknown/debt, never blocking」「AT-003 reconcile(): intake divergence is not a fact; primary still is」「AT-005 reconcile(): primary unreadable = fail-closed (hard constraint)」。
- 门禁源码注释：`lifecycle/raw-reconciliation-gate.py:129-132`「Gate subprocesses launched by wt-create do not inherit the runtime's sourced config, so reading os.environ alone degrades to legacy all-platform mode and a missing intake replica wrongly blocks the worktree」。
- 门禁源码注释（被现实违反）：`sync/platform-adapter.py:3818-3819`「#4166: single-platform write used by bin/issue-sync and bin/issue-sync-bootstrap so no shell script calls `gh`/`gitee-issue.py` for a write.」——但 `cmd-close.sh:78,80`、`lib-platform.sh:104,228`、`runtime/freely:23259,23262` 仍在直连。
- 既有同类实现：`platform-adapter.py:1665 role_env_with_config()`（config 基线 + env 覆盖的现成真源）。

判定（五选一）：**设计不完整**。

- 证据：角色模型与 `reconcile()` 的 role-based 分支设计正确且已落地；但（a）adapter 写/读路径仍有 14+ 处遍历全部 handler 或 `configured_platforms()`；（b）平台 I/O 仍有 6 类直连通道；（c）CI 角色无 adapter 消费者、`ci_required` 未接线；（d）平台清单在 9 处硬编码 github/gitee。
- 次要发现（**实现偏差**，随 §B 一并修）：`pr_open_check`（:2999-3020）primary 优先但仍允许其他平台回退满足门禁；`doing_status`（:1938-1975）`holders` 跨全部 configured，而 `claim_doing`/`release_doing` 只作用于 claim 集合 → `wt_claim_decision`（:2024-2050）可被 intake 上的 doing 阻塞，却没有任何路径能释放它（判得出来、放不掉）。
- 与既有断言的冲突：有。冲突方为 umbrella 立项文本（已过期，见矛盾 1）、IL1ZCB 方案第 1 条（矛盾 4）、我先前对 IL28NH 的判断（矛盾 5）。谁该改：umbrella 正文与 IL1ZCB 评论由本轮改；其余 issue 的 owner 判定不受影响。
- 影响面：issue 写/读事实判定、doing 认领与释放、PR 门禁、代码分发与远端分支删除、CI 合并门禁、平台清单可扩展性。

### 0.1 全局适配反思（四问）

- Q1 类别：生命周期变更（平台角色在写/读/认领/PR/CI 上的落地）+ 副本传播（intake 镜像语义）+ 流程能力（CI 角色）。
- Q2 职责边界：`platform_roles.resolve_roles` 拥有角色判定；配置读取归一个 helper（当前 adapter 与 gate 各有一份）；adapter 是唯一平台 I/O 实现；`raw_reconciliation.reconcile` 拥有副本事实判定。消费点只调用，不得自行解析角色或平台集合。
- Q3 结构性冲突：按字面实现「任一平台有 OPEN PR 即满足门禁」「intake 缺副本即拒绝」都会产生反设计（把 intake 变回事实源）。→ 问题定义必须写成 primary-only 事实 + 显式降级 debt。
- Q4 门禁失配：现有门禁维度是「副本一致性 / PR 存在性」，本轮维度是「事实源角色」。不一致处先改判据模型（primary-only、intake 观测化），不放宽任何门禁强度，也不新增绕过开关。

## discovery

角色模式（primary=gitee / intake=github）在本仓已部分生效：代码分发与 issue 写/认领已 primary-only，副本门禁已 role-based。仍然相关且 P0：adapter 14+ 处写/读路径、6 类直连 I/O、CI 角色、平台清单硬编码会让 intake 继续被写入、被当作事实源、被当作阻塞源。

## research（HEAD `3a772daac` 实测）

已落地（不得重复实现）：

- `role_env_with_config()`（`platform-adapter.py:1665-1685`），4 处 `resolve_roles` 全部使用（:1715/:1761/:3009/:3095）；`raw-reconciliation-gate.py:133-140` 以 config 为基线。owner：`I-20261211T080723Z-A`（completed）。
- `guarded_pr_update`（:3088-3100）：`platforms = [roles.primary]`，`non_code = intake | ci`。owner：`I-20261211T144856Z-A`（completed）。
- `_issue_write_targets`（:1706-1723）与 `_claim_platforms`（:1750-1762）已 role-aware；`close_issue`（:2112）、`update_issue`（:2310）、`claim_doing`（:1994）已消费。

仍 role-blind（§B 证据）：

- 写：`create_pr`（:2851，遍历 `_handlers()`）、`pr_create_with_claim`（:2855-2880，用 `configured_platforms()[0]`＝配置顺序而非 primary，且无调用者）、`add_comment`（:2291）、`close_dropped`（:2145）、`close_issue_by_raw_key`（:2259）、`close_local_id`/`_close_from_truth`（:2722）、`close_local_ids`（:2794）、`create_discussion`（:3235）、`close_discussion`（:3257）、`_comment_via_local_issue`（:3268）、`delete_comment`（:3292）、CLI `issue-write-one`（:3829，按平台名直取 handler，绕过角色过滤）、`set_assignee`/`check_and_claim_assignee`（:2828/:2832）。
- 读：`doing_status`（:1938-1975，holders 未按 claim 集合过滤）+ `wt_claim_decision`（:2024-2050）、`search_raw_issue`（:2329）、`discover_raw_replicas`（:2605）、`_resolve_issue_state`（:3326）、`find_prs_by_raw_key`（:2967-3010，primary 优先排序但仍返回全部平台）、`pr_open_check`（:2999-3020，非 primary 可作回退事实）。
- `pull_raw_issue`（:3393）物化后由 `sync/raw-issue-pull:132-141` 无条件执行 `bin/issue-sync create`，`bin/issue-sync.d/cmd-create.sh` 硬编码 github+gitee、无角色过滤。

本会话现场复现（可复跑）：

- R1（历史，HEAD `7826625`）：未导出角色 env 时 `wt-create` 被 gate 拦下（`decision=block`，`github: missing`）；导出配置声明角色后 `decision=allow, role_based=true`。HEAD `3a772daac` 上不导出 env 也 `allow`（已修）。
- R2（HEAD `3a772daac`，仍存在）：`wt-create` 的 pull 阶段在 **intake（github）新建 issue `#5504`**，随后 `[issue-sync] skip create: raw-20261212T045433Z already on Gitee`。→ intake 零 create 不变量当前不成立。
- R3（HEAD `3a772daac`）：`search-all` 报 `github: ok` 但对已知 OPEN 的 `#5504` 零命中。
- R4（HEAD `3a772daac`）：`check_and_claim_assignee` 在 gitee 返回 `HTTP 403 负责人不在仓库内`，pull 以 WARNING 继续（intake 侧 assignee 写入语义需一并收敛到 primary）。
- R5：`doing-status 20261211T073616Z` → `holders=["gitee","github"]`；`20261211T142349Z` → `holders=["gitee"], degraded=["github"]`。

§C I/O 通道（HEAD `3a772daac` 复核）：

- `bin/issue-sync.d/cmd-close.sh:78,80`（`gh issue list` 回退搜索）、`lib-platform.sh:8`（`gh repo view`）、`lib-platform.sh:104,228`（直连 `runtime/gitee-issue.py`）、`runtime/freely:23259,23262`（崩溃上报 `gh issue list` + `gh issue comment`）、`pr-merge-guarded:433,445`（`gh api` check-runs）、`pr-merge-guarded:1021,1132` 与 `pr-review-guarded:168`（`gh pr list`）、`worktree/wt-close:1405-1448`（对所有 git remote 删分支）、`worktree/wt-close:1796-1840`（legacy `git push origin develop:develop`）、`bin/gitee-issue`、`.githooks/bin/{gh,git}`（硬编码 `/opt/homebrew/bin/gh`、`/usr/bin/git`，未接入 PATH，不拦截 `gh issue create/comment/list`、`gh api`、`gh pr list`）。
- `bin/issue-sync:170-171` 仍用 `gh repo view` / git remote URL 决定仓库；`bin/issue-sync-batch.py:112` 硬编码 `primary_platform: github`；`sync/issue-sync-bootstrap` 仍以 `issue-write-one github delete` 删除 intake issue。

§D CI（HEAD `3a772daac`）：`list_ci_checks` 存在但无角色接线；`platform-roles.sh:freely_ci_branch_push_best_effort` 是唯一消费者；`freely init` 的角色 upsert 只写 primary/intake，无 `FREELY_CI_PLATFORM` / `FREELY_CI_REQUIRED`；本仓 `.freely/config.toml` 无 CI 键。

## 治理动作：多 issue 归并表（三态）

| raw | 平台 | doing | 判定 | 本轮动作 |
|---|---|---|---|---|
| raw-20261211T164925Z | IL295O | 无 | 部分覆盖（「5 套实现」中 origin-URL 推导实为 init 播种，见矛盾 2） | 保持并入 §A，表述按本轮纠正 |
| raw-20261211T170302Z | IL296A | 无 | 完全合并 | 并入 §A（平台清单） |
| raw-20261211T165154Z | IL295Q | 无 | 完全合并 | 并入 §B（写路径） |
| raw-20261211T165348Z | IL295S | 无 | 完全合并 | 并入 §B（读路径） |
| raw-20261211T165454Z | IL295U | 无 | 完全合并 | 并入 §C1（issue-sync 家族） |
| raw-20261211T165739Z | IL295Y | 无 | 完全合并 | 并入 §C2（adapter 外直连） |
| raw-20261211T165944Z | IL2965 | 无 | 部分覆盖（`guarded_pr_update` 代码分发已 primary-only） | 并入 §C3，范围缩小为 wt-close 删分支/推送、freely followthrough、裸 push |
| raw-20261211T170123Z | IL2969 | 无 | 完全合并 | 并入 §D |
| raw-20261210T113638Z | IL1YL4 | 无 | 部分覆盖（gate/adapter 已读 config） | 并入 §A：残留为解析入口去重 + raw frontmatter 角色字段一致性 |
| raw-20261211T160640Z | IL292B | 无 | 完全合并 | 并入 §B：`find_prs_by_raw_key` 跨平台重复判定必须 primary-only |
| raw-20261210T135411Z | IL1ZCB | 无 | 部分覆盖（`pr_open_check` 已 primary-first 且 unknown≠无 PR） | 并入 §B/§C；**纠正其方案第 1 条**（矛盾 4） |
| raw-20261211T073832Z | IL259A | 无 | 部分覆盖（`_claim_platforms` 已读 config） | 并入 §B：残留为 holders 与 claim 集合不一致（判得出来放不掉） |
| raw-20261211T142713Z | IL28NH | 无 | 完全合并（修正先前判断，矛盾 5） | 并入 §B（读路径 + 降级语义） |
| raw-20261210T142756Z | IL1ZGR | 无 | **完全覆盖**（`I-20261211T080723Z-A` + `I-20261211T144856Z-A` 已 completed） | 不并入；评论留覆盖者证据，建议其 owner 以 dropped 收口 |
| raw-20261211T164730Z | IL295K | gitee | 已被他人认领；核心根因已由 `I-20261211T080723Z-A` 覆盖 | 不动；umbrella 只依赖契约，不预设实现位置 |
| raw-20261211T073716Z | IL2577 | 无 | 部分覆盖 | 保持独立：umbrella 只收「PR 标签写入必须走 adapter」；PR doing 打/摘/读/接管、释放路径、归属记录归 IL2577。依赖顺序：§B 先落 |
| raw-20261211T080825Z | IL25TO | 无 | 依赖排序 | 保持独立：搬运 / sweep / debt 落盘 / 状态面归 IL25TO；umbrella §B4 只定义降级与 debt 语义 |
| raw-20261211T073616Z | IL256Y | gitee+github | 已被认领 | 不动；§B 的 claim 集合语义需与其 doing label API 对齐 |
| raw-20261211T082157Z | IL260A | gitee | 已被认领；前提受 §C3 影响 | 不并入；§C3 落地后 intake 不再收代码，「双平台 develop 同步」需复核 |
| raw-20261211T142349Z | IL28N6 | gitee | 已被认领；与 IL2577 重叠 | 不动 |
| raw-20261211T170441Z | IL296C | 无 | 独立前置（文档 / LAWS 仍写「双平台」） | 保持独立，不并入 |
| raw-20261210T102516Z | IL1Y6N | 无 | 无关（sync-tooling 同名 cp 覆盖） | 不动 |

### 待 absorbed 清单（B2 产出 I-* 后，由 `freely issue-sync promote-finalize` 逐个收口）

`raw-20261211T164925Z`（IL295O）、`raw-20261211T170302Z`（IL296A）、`raw-20261211T165154Z`（IL295Q）、`raw-20261211T165348Z`（IL295S）、`raw-20261211T165454Z`（IL295U）、`raw-20261211T165739Z`（IL295Y）、`raw-20261211T165944Z`（IL2965）、`raw-20261211T170123Z`（IL2969）、`raw-20261210T113638Z`（IL1YL4）、`raw-20261211T160640Z`（IL292B）、`raw-20261210T135411Z`（IL1ZCB）、`raw-20261211T073832Z`（IL259A）、`raw-20261211T142713Z`（IL28NH）。

约束（不得提前）：`absorbed` 需要 `absorbed_into` 指向真实 `I-*` 且有 `completed_at`（`lifecycle/raw_metadata_contract.py:176-198`）；`raw_closeout_gate` 只承认「完成/吸收」与「B1 研究后 dropped」两条合法关闭理由，且要求走过 B1 的本地工位。`wt-close --platform-only` 不调该 gate、会对所有平台关闭并留下本地 `platform_state: open` 的不一致，**不得用于本清单**。

## 边界与既有 epic

- `platform/capability-roles-primary-authority`（`I-20261207T072749Z-A`，`in_dev`）：角色语义与阶段划分归它；本 umbrella 只做落地收敛，不重议语义。其 `verification/tasks.md` A10b（`ci_required=1`）未实现，由 §D 承接。
- `platform/adapter-roles-config-env`（`I-20261211T080723Z-A`，completed）：config 真源接线已完成，§A 不重复。
- `platform-sync/pr-plan-intake-role`（`I-20261211T144856Z-A`，completed）：PR plan 角色化已完成，§C3 不重复。
- `platform/pr-lifecycle-roles`（`I-20261211T082251Z-A`，completed）：verdict / close-pr 已走 primary，§B 不重复。
- `platform/platform-roles`、`platform/platform-roles-remote-resolution`：shell 侧 remote 名解析归它们；§A 只要求收敛到同一角色入口。
- `platform/issue-sync-entrypoint`、`platform/issue-sync-modules`：§C1 改的是角色与 I/O 通道，不改其命令契约。
- `platform/doing-claim-lifecycle`、`platform/doing-claims`、`platform/doing-status-readonly`：§B 只统一 claim/status/release 的平台集合，不改 doing 标签语义。
- `platform/raw-replica-reconciliation`：`reconcile()` 的 role-based 分支已正确，§B 只要求读路径与它一致。

## Brainstorm

### Option A: 单 candidate 一次落地（全部 §A–§D 一个 I-*）

- 优点：契约与实现一次闭合，无中间态。
- 缺点：改动面跨 adapter / issue-sync / worktree / runtime / guard shim，单 PR 无法评审与回滚；§D 依赖 §A 的配置键，§B/§C 可并行却被强行串行。

### Option B: 四个 candidate 按不变量分组（§A / §B / §C / §D），契约一次定界、实现分片

- 优点：契约（共享不变量 1–7）在 B1 一次写清，各分片只实现不重新解释；§B ∥ §C 可并行；每片可独立 RED→GREEN→PR。
- 缺点：需要一条「中间态不允许两套写路径」的回归守卫，否则分片会各自加兼容层。

### Option C: 先只做 §A，其余保持现状

- 优点：最小改动。
- 缺点：§A 单独落地不改变任何用户可见行为（角色解析已接 config），无法验证 intake 零写入不变量；重复实现风险仍在。

## Decision: Option B

- 理由：兼容负担来自「共享不变量被拆开」，不是 raw 数量。契约一次定界 + 四个不变量分片，既避免中间态双写路径，又保留并行与可回滚。
- 回归守卫（写入 §A/§B/§C 的 acceptance）：真实命令链路断言 intake 零 create / 零 PR / 零代码写入 / 零分支删除 / 零 claim / 零事实判定；源码级扫描禁止第二处角色解析实现与平台字面量。
- 顺序：§A →（§B ∥ §C）→ §D；IL296C（文档 / LAWS）为可并行的法律前置。

## Candidate

- candidate_id: C-20261212T045433Z-A（§A）、C-20261212T045433Z-B（§B）、C-20261212T045433Z-C（§C）、C-20261212T045433Z-D（§D）
- status: proposed（边界已定，待 B2 物化 I-*）
- milestone: M-20261212T045433Z-A
- 下一跳：`freely-doc-B2_IBM-execution`（为四个 candidate 物化 `I-20261212T045433Z-A/B/C/D`）
