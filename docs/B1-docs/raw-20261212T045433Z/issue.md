---
schema_version: '1'
local_id: raw-20261212T045433Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261212T045433Z-A
platform_ids:
  gitee:
    issue_id: IL2ALB
    url: https://gitee.com/zhaoquan/freely/issues/IL2ALB
    synced_at: ''
  github:
    issue_id: '5504'
    url: https://github.com/chatterzhao/freely/issues/5504
    synced_at: '2026-12-12T05:06:57Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/issues/I-20261212T045433Z-A.md
last_synced_comment_at:
  github: '2026-12-12T05:27:58Z'
  gitee: '2026-12-12T05:27:58Z'
hash: ''
created_at: '2026-12-12T04:54:35Z'
updated_at: '2026-12-12T12:45:36Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261212T045433Z-A
- I-20261212T045433Z-B
- I-20261212T045433Z-C
- I-20261212T045433Z-D
source_candidate: ''
completed_at: '2026-12-12T11:02:00Z'
closeout_note: ''
severity: P0
---

# fix: 仓库平台角色落地收敛 umbrella（解析/adapter/IO 收敛/CI）

<!-- workflow_kind: fix -->

## 现象

本 raw 是**合并 umbrella**：把 9 个已落库的 raw（角色与平台解析、adapter 角色化、平台 I/O 收敛、CI 角色）收成一条契约 + 四个不变量分组，避免分散实现时互相牵制、反复设计兼容层。全部条目与证据原样保留，每条标注来源 raw 与平台 issue id。

来源 raw（均 open 且无 doing）：

- raw-20261211T164925Z / IL295O（P1）角色真源 5 套实现
- raw-20261211T165154Z / IL295Q（P1）adapter 写路径不认角色
- raw-20261211T165348Z / IL295S（P1）adapter 读路径把 intake 当事实源
- raw-20261211T165454Z / IL295U（P1）issue-sync 家族不认角色且绕过 adapter
- raw-20261211T165739Z / IL295Y（P1）adapter 之外 6 处直连平台 I/O
- raw-20261211T165944Z / IL2965（P0）代码推送路径不认角色
- raw-20261211T170123Z / IL2969（P2）CI 角色无 adapter 消费者
- raw-20261211T170302Z / IL296A（P2）平台清单硬编码 github/gitee
- raw-20261211T170441Z / IL296C（P2）文档与 LAWS 仍写「双平台」——**不并入**，作为独立前置

前置（不并入，已被他人认领）：raw-20261211T164730Z / IL295K —— 角色配置只到达 feedback 路径，其余命令静默退回 legacy。本 umbrella 只依赖其**契约**（单一角色解析入口 + 配置声明角色但解析失败时 fail-closed），不预设实现位置。

## 根因

兼容负担的来源不是 raw 数量，而是**共享不变量被拆开**：若「角色解析」先落、「adapter 角色化」后落，中间态必须同时支持有角色 / 无角色两套写路径与事实判定。因此契约必须一次设计、一次落地，实现再切分。

## 影响

角色模式下（主仓 gitee / intake github）实际发生：分支与 PR 被推到 intake 并在 intake 建 PR、doing 被打到 intake、issue 在 intake 被新建甚至删除、intake 副本状态与 assignee 可阻塞 wt-create 与 raw 物化、intake 成为事实源。门禁发现不了：现有角色测试都直接给 env 注入角色，没有覆盖真实命令链路。

## 修复方案

### 共享契约（一次设计，禁止各分片自行解释）

1. **单一角色解析入口**：配置（.freely/config.toml）→ sync/platform_roles.py；env 只作显式覆盖；shell 侧经薄封装消费同一结果。
2. **fail-closed**：配置声明了 FREELY_PRIMARY_PLATFORM 但解析失败 / 不在 configured 集合时必须报错，禁止静默退回「所有平台皆权威」。
3. **写**：required = primary；intake 仅对**已存在副本**做 best-effort 镜像，失败记 debt，永不硬失败；intake 永不 create / PR / 推代码 / 认领。
4. **读**：primary-first；intake 仅在主仓不可读时作**显式降级**并记 debt / receipt；阻塞判定（claim / assignee / state / PR 门禁）只取主仓。
5. **代码分发**：primary only；CI 走 best-effort 通道；intake 永不收代码。
6. **平台 I/O 单通道**：sync/platform-adapter.py 是唯一平台读写实现。
7. **不变量回归（真实链路，不靠 env 注入）**：intake 零 create、零 PR、零代码写入、零分支删除、零 claim、零事实判定。

### §A 角色与平台解析单一真源（配置驱动）

来源：IL295O + IL296A + IL2969（配置部分）

- §A1 角色解析唯一入口。现状 5 套实现：sync/platform_roles.py:69-95（env，adapter 与 lifecycle/raw-reconciliation-gate.py:127 唯一使用）；runtime/platform-roles.sh（读配置 + 解析真实 remote 名）；runtime/lib/common.sh:40-110 detect_repo_platform_roles()（从 origin URL 推导 primary=github|gitee，硬编码 github.com / gitee.com，**不读配置**）；worktree/pr-merge-guarded:26 就地 grep；runtime/freely:21454-21463 另一套 grep + upsert。另有 runtime/task-lifecycle-scan.py:638 用 issue id 形状推断平台（纯数字=github，否则=gitee）。要求：删除 origin-URL 推导、就地 grep、第二套 upsert、id 形状推断。
- §A2 平台清单配置化。adapter 只注册 github / gitee；platform-adapter.py:1545-1560 detected_git_remote_platforms() 与 runtime/lib/common.sh:40-51 detect_repo_platforms() 只匹配 github.com / gitee.com；sync/platform_credentials.py:59 默认 "gitee,github"；lifecycle/issue-adopt.py:120 限定 github|gitee；lifecycle/meta_scaffold.py:80,347 默认 primary="github"；runtime/credentials-setup.sh:156-188 只引导两平台；runtime/discussion_events.py:69 硬编码 github: 前缀；runtime/task-lifecycle-scan.py:547-550 硬编码远端探测；runtime/freely:25150 文案提到 GitCode 但无任何支持。要求：handler 注册表为唯一实现点，逻辑层去字面量，默认值不得暗示具体平台。
- §A3 配置键完整性：primary / intake / ci / ci_required 四键的 upsert 与引导（现状 runtime/freely:21454-21463 只写 primary / intake）。
- §A4 fail-closed：角色或平台配置错误、未知平台不得静默 legacy、不得静默失效。
- §A5 回归守卫：全仓不得出现第二处角色解析实现（源码级扫描）；配置新增第三个平台时探测 / 凭据 / scan / issue-adopt / scaffold 不得失败或误判。

### §B adapter 全路径角色化（写 + 读）

来源：IL295Q + IL295S

- §B1 写路径单一 target resolver（现状只有 _issue_write_targets:1563 与 _claim_platforms:1607 认角色）。
- §B2 写路径逐条清单：create_pr:2708-2709 与 CLI create-pr:3599（遍历 _handlers()）；pr_create_with_claim:2712-2725（用 configured_platforms()[0]——配置顺序而非 primary——建 PR 并打 doing）；add_comment:2148-2164；CLI comment → _comment_via_local_issue:3120-3144（三处遍历 _handlers()）；create_discussion:3087-3089、close_discussion:3109-3111；delete_comment:3144-3154；close_dropped:2002-2016；close_issue_by_raw_key:2116-2127；close_local_id / _close_from_truth:2579-2611；close_local_ids:2651-2667；release_doing(for_close=True):1945（扫所有 configured）；CLI issue-write-one:3669-3710（按平台名直取 handler，绕过角色过滤）；set_assignee / check_and_claim_assignee:2685-2699；find_prs_by_raw_key:2824-2830；pr_open_check:2854-2903（非主仓可作回退事实满足 PR 门禁）。
- §B3 读路径 primary-first：pull_raw_issue:3245-3300（未指定 preferred 时取 next(iter(readable)) = **配置顺序**而非 primary；对每个 readable 平台调 check_and_claim_assignee:3295-3305，在 intake 写 assignee，遇 "already assigned to" 直接 FATAL）；doing_status:1795-1832（从所有 configured 收集 holders）+ wt_claim_decision:1881-1921（holders 非空即 exit 3）；search_raw_issue:2186-2197、discover_raw_replicas:2462-2467、_resolve_issue_state:3178-3185。
- §B4 降级与 debt 语义：intake 降级必须显式 + receipt，不得静默；pull_raw_issue 默认 preferred = primary，assignee 写入只对主仓。
- §B5 回归：intake 零 create / 零 PR / 零 claim / 零事实判定（真实链路断言）。

### §C 平台 I/O 收敛到 adapter + 角色接线

来源：IL295U + IL295Y + IL2965

- §C1 issue-sync 家族：bin/issue-sync:170-171 用 _gh_repo（gh repo view）与 _gitee_repo（git remote URL）决定仓库，**不读配置**；cmd-create.sh:41-110 对 github 与 gitee 无条件 create（会在 intake 新建）；cmd-update.sh:29-48、cmd-comment.sh:34-59、cmd-close.sh:101-117 双写；lib-platform.sh:104,228 直连 runtime/gitee-issue.py（绕过 adapter）、:50 用 issue-write-one github（硬编码平台名）；cmd-close.sh:78,80 直接 gh issue list 回退搜索（可能把 intake 同名 issue 当关闭目标）；lib-replica.sh:56 for platform in github gitee；cmd-comment-delete.sh:12-13 只允许 github|gitee；bin/issue-sync-batch.py:112 硬编码 primary_platform: github；sync/issue-sync-bootstrap:31-48 强制要求 GitHub 仓库并用 issue-write-one github delete **删除** intake issue。
- §C2 adapter 外直连点：bin/gitee-issue（一等 bin 入口，直接 exec runtime/gitee-issue.py）；runtime/freely:23368-23371（崩溃上报 gh issue list + gh issue comment 写 $FREELY_REPO_URL）；worktree/wt-close:1403-1447（Phase 4 对**所有** git remote 删分支）；worktree/pr-merge-guarded:433,445（gh api check-runs，硬编码 GitHub）；pr-merge-guarded:944,1047 与 pr-review-guarded:168（gh pr list）；.githooks/bin/gh、.githooks/bin/git（硬编码 /opt/homebrew/bin/gh、/usr/bin/git，Windows 不可用；无任何 hook 把 .githooks/bin 加入 PATH；文案仍是「双平台」；**不拦截** gh issue create/comment/list、gh api、gh pr list）。
- §C3 代码分发：platform-adapter.py:2943-3077 guarded_pr_update（无角色 env 时对每个 configured 平台 push_then_ensure_pr:3043-3066，pr-create-guarded:594 正是这条链且不 source 角色）；runtime/freely:27153-27180（develop followthrough 推所有远端）；runtime/freely:27190（裸 git push）；runtime/freely:20397（远端分支删除）；worktree/wt-close:1840（legacy git push origin develop:develop）。
- §C4 guard 层：shim 可移植路径 + 拦截清单（含 issue create/comment/list、api、pr list）+ 角色语义文案。
- §C5 回归：intake 远端零代码写入 + 零分支删除。

### §D CI 角色行为

来源：IL2969（行为部分）

- §D1 adapter 增加 ci 角色消费者与按配置平台查 check-run（现状 list_ci_checks 存在但无角色接线；platform-roles.sh:freely_ci_branch_push_best_effort 是唯一消费者）。
- §D2 ci_required=0/1 双取值都真实生效：1 = 等待 check run 成功才允许合并（需定义等待上限与失败降级），0 = 只留证据 / 待办。B2 verification/tasks.md:15 记录 A10b 未实现。
- §D3 pr-merge 的 CI 判定改走 adapter（现状 pr-merge-guarded:433,445 硬编码 gh api）。
- §D4 与 §A3 的配置键接线；本仓 .freely/config.toml 目前无任何 CI 键。

## 依赖顺序与切分建议

- 顺序：§A →（§B ∥ §C）→ §D；IL296C（文档 / LAWS）为可并行的法律前置。

## B1 复核（2026-12-12，基线 `develop@3a772daac`）

立项文本基于 `7826625`，其间 `develop` 已前进，以下前提**已被他人落地，不得重复实现**：

- adapter 4 处 `resolve_roles` 全部走 `role_env_with_config()`（`platform-adapter.py:1665/1715/1761/3009/3095`）；`raw-reconciliation-gate.py:133-140` 以 config.toml 为角色基线。owner：`I-20261211T080723Z-A`（completed）。实测不导出任何角色 env，gate 返回 `role_based=true, primary=gitee, intake=[github], decision=allow`。
- `guarded_pr_update`（:3088-3100）代码分发已 primary-only（`non_code = intake | ci`）。owner：`I-20261211T144856Z-A`（completed）。
- `_issue_write_targets`（:1706）与 `_claim_platforms`（:1750）已 role-aware，`close_issue` / `update_issue` / `claim_doing` 已消费。

因此 §A 重定界为「**解析入口去重 + 平台清单去硬编码 + 配置键完整 + fail-closed**」，不再是「接 config 真源」。

本轮自我纠正：

- `detect_repo_platform_roles()`（`lib/common.sh:58-70`）只在 `freely init`（`runtime/freely:21344-21360`）且未配置角色时播种，不是运行期第二真源。
- `release_doing(for_close=True)`（:2088）扫全部 configured 是有意设计（清理 intake 历史残留），不是 role-blind 缺陷，已从 §B2 移除。

本轮新增并入（均 open 且无 doing）：

- `raw-20261210T113638Z` / IL1YL4 → §A（残留：解析入口去重 + raw frontmatter 角色字段一致性）
- `raw-20261211T160640Z` / IL292B → §B（`find_prs_by_raw_key` 跨平台重复判定必须 primary-only）
- `raw-20261210T135411Z` / IL1ZCB → §B/§C；**其修复方案第 1 条「任一配置平台存在 OPEN PR 即满足」与角色契约冲突，以契约为准**（PR 门禁事实只取 primary）
- `raw-20261211T073832Z` / IL259A → §B（残留：`doing_status` holders 未按 claim 集合过滤，`wt_claim_decision` 判得出来放不掉）
- `raw-20261211T142713Z` / IL28NH → §B（修正先前「相关不并入」的判断：intake 缺副本即拒绝编辑，属读路径/降级语义）

不并入但已定性：

- `raw-20261210T142756Z` / IL1ZGR：**已被 `I-20261211T080723Z-A` + `I-20261211T144856Z-A` 完全覆盖**，建议其 owner 以 dropped 收口。
- `raw-20261211T073716Z` / IL2577：保持独立（PR doing 生命周期与释放路径），umbrella 只收「PR 标签写入必须走 adapter」。
- `raw-20261211T080825Z` / IL25TO：保持独立（intake→primary 搬运 / sweep / debt 落盘 / 状态面），umbrella §B4 只定义降级与 debt 语义。
- `raw-20261211T082157Z` / IL260A：前提受 §C3 影响（intake 不再收代码），§C3 落地后需复核。
- `raw-20261211T164730Z` / IL295K、`raw-20261211T073616Z` / IL256Y、`raw-20261211T142349Z` / IL28N6：已被他人认领，不动。

现场复现证据（可复跑）：`wt-create` 的 pull 阶段在 **intake（github）新建 issue #5504**（`raw-issue-pull:132-141` 无条件 `issue-sync create` + `cmd-create.sh` 硬编码 github+gitee）；`search-all` 报 `github: ok` 却对已知 OPEN 的 `#5504` 零命中 → intake 搜索的 ok 不等于命中。

B1 产物：`docs/B1-docs/raw-20261212T045433Z/brainstorms.md`、`candidates.md`（`C-20261212T045433Z-A/B/C/D`）、`docs/milestones.md` 的 `M-20261212T045433Z-A`。

> **Freely 治理**：这是 raw issue `raw-20261212T045433Z`。实现前请用 `wt-create --raw-key 20261212T045433Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261212T052705Z

**B1 复核完成（基线 `develop@3a772daac`）**。本评论承载平台可见的复核结论——正文超过 `BODY_MAX_LINES=80`，push 时 `## B1 复核` 段会被投影截断，完整文本以本地 `docs/B1-docs/raw-20261212T045433Z/issue.md` 为真源。

**立项前提已被他人落地，不得重复实现**：

- adapter 角色解析全部走 `role_env_with_config()`（`platform-adapter.py:1665/1715/1761/3009/3095`），`raw-reconciliation-gate.py:133-140` 以 `.freely/config.toml` 为角色基线 → owner `I-20261211T080723Z-A`（completed）。实测不导出任何角色 env，gate 返回 `role_based=true, primary=gitee, intake=[github], decision=allow`。
- `guarded_pr_update`（:3088-3100）代码分发已 primary-only（`non_code = intake | ci`）→ owner `I-20261211T144856Z-A`（completed）。
- `_issue_write_targets`（:1706）与 `_claim_platforms`（:1750）已 role-aware，`close_issue` / `update_issue` / `claim_doing` 已消费。

**§A 因此重定界**为「解析入口去重 + 平台清单去硬编码 + 配置键完整（primary/intake/ci/ci_required）+ fail-closed」，不再是「接 config 真源」。

**本轮自我纠正**：

- `detect_repo_platform_roles()`（`lib/common.sh:58-70`）只在 `freely init` 且未配置角色时播种，不是运行期第二真源。
- `release_doing(for_close=True)`（:2088）扫全部 configured 是有意设计（清理 intake 残留），已从 §B2 缺陷清单移除。

**本轮新增并入**（均 open 且无 doing）：`raw-20261210T113638Z`/IL1YL4 → §A；`raw-20261211T160640Z`/IL292B → §B；`raw-20261210T135411Z`/IL1ZCB → §B/§C（**其「任一配置平台存在 OPEN PR 即满足」与角色契约冲突，以契约为准：PR 门禁事实只取 primary**）；`raw-20261211T073832Z`/IL259A → §B；`raw-20261211T142713Z`/IL28NH → §B（修正先前「相关不并入」的判断）。

**不并入但已定性**：`raw-20261210T142756Z`/IL1ZGR 已被 `I-20261211T080723Z-A` + `I-20261211T144856Z-A` 完全覆盖，建议其 owner 以 dropped 收口；`raw-20261211T073716Z`/IL2577 与 `raw-20261211T080825Z`/IL25TO 保持独立；`raw-20261211T082157Z`/IL260A 前提受 §C3 影响，§C3 落地后复核；IL295K / IL256Y / IL28N6 已被他人认领，不动。

**待 absorbed 清单（13 条，B2 产出 I-* 后逐个 `freely issue-sync promote-finalize` 收口，不得提前、不得用 `wt-close --platform-only`）**：IL295O、IL296A、IL295Q、IL295S、IL295U、IL295Y、IL2965、IL2969、IL1YL4、IL292B、IL1ZCB、IL259A、IL28NH。

**现场复现证据（可复跑）**：`wt-create` 的 pull 阶段在 **intake（github）新建 issue #5504**（`raw-issue-pull:132-141` 无条件 `issue-sync create` + `cmd-create.sh` 硬编码 github+gitee）；`search-all` 报 `github: ok` 却对已知 OPEN 的 `#5504` 零命中 → intake 搜索的 ok ≠ 命中。

**B1 产物**：`docs/B1-docs/raw-20261212T045433Z/brainstorms.md`、`candidates.md`（`C-20261212T045433Z-A/B/C/D`，`design_verdict: 设计不完整`）、`docs/milestones.md` 的 `M-20261212T045433Z-A`（status: active）。

#### resolution-20261212T110500Z
- status: adopted
- reason: 该复核结论已逐条落地——§A 按「解析入口去重 + 平台清单去硬编码 + 配置键完整 + fail-closed」重定界（`role_env_with_config` 为唯一 config→roles 合并入口、`registry_remote_hosts` 去平台字面量、`resolve_roles` 保留声明值并出 diagnostics）；IL1YL4 并入 §A、IL292B/IL1ZCB/IL259A/IL28NH 并入 §B/§C 并已在 I-20261212T045433Z-{A,B,C,D} 实现；「PR 门禁事实只取 primary」按契约执行（`pr_open_check` / `find_prs_by_key` 的 intake 结果降级为观测）。
- resolved_by: workbuddy-agent

### comment-20261212T110203Z
- source: system
- event: promote_finalized
- children: ["I-20261212T045433Z-A", "I-20261212T045433Z-B", "I-20261212T045433Z-C", "I-20261212T045433Z-D"]

拆解为以下任务:
1. [I-20261212T045433Z-A](will-be-updated)
2. [I-20261212T045433Z-B](will-be-updated)
3. [I-20261212T045433Z-C](will-be-updated)
4. [I-20261212T045433Z-D](will-be-updated)
