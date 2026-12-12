# Candidates

## C-20261212T045433Z-A: §A 角色与平台解析单一真源（配置驱动）

- candidate_format_version: v2
- title: 角色解析入口去重 + 平台清单去硬编码 + 配置键完整 + fail-closed
- status: promoted
- design_verdict: 设计不完整
- milestone: M-20261212T045433Z-A
- anchor_refs: sync/platform_roles.py 角色语义原文；scripts/tests/test-platform-capability-roles.py AT-002/AT-003/AT-005；platform-adapter.py:1665 role_env_with_config；raw-reconciliation-gate.py:129-140
- decision_reason: 角色模型与 config 真源接线已由 I-20261211T080723Z-A 落地；剩余缺口是同一职责的多份实现与平台字面量，会让新增平台与配置错误静默失效
- next_action: 已物化为 I-20261212T045433Z-A 并完成 RED→DEV→GREEN；等待 pr-review / pr-merge 收口
- revisit_trigger: 若 platform-roles.sh 或 gate 改为统一调用 adapter 的角色入口，或配置新增第三个平台，则复核本 candidate 的验收范围
- acceptance_criteria:
  - 全仓只有一处 config→roles 合并实现（adapter role_env_with_config 或等价单一 helper），raw-reconciliation-gate 不再内联第二份
  - shell 侧（platform-roles.sh、pr-merge-guarded:26 就地 grep）经同一入口取角色，不得自行解析配置
  - 删除 task-lifecycle-scan.py:637-638 的 issue id 形状平台推断与 :547-550 的硬编码远端探测
  - 平台清单只在 handler 注册表实现：detected_git_remote_platforms（:1688）、lib/common.sh:43、credentials 默认值、issue-adopt、meta_scaffold 默认 primary、credentials-setup、discussion_events 不得再出现 github/gitee 字面量
  - freely init 的角色 upsert 覆盖 FREELY_CI_PLATFORM / FREELY_CI_REQUIRED（现状只写 primary/intake）
  - fail-closed：配置声明了 primary 但解析失败或不在 configured 集合时报错，不静默退回 legacy；未声明角色时保持 legacy 行为不变
  - raw issue frontmatter 的 primary_platform / channel 与配置角色冲突时有明确判定（IL1YL4 残留）
  - 源码级扫描守卫：不得出现第二处角色解析实现
- promotion_gate: 上述验收全部 RED→GREEN，且真实命令链路回归证明未声明角色的项目行为不变
- open_questions:
  - 角色入口归 adapter（Python）还是独立模块，shell 侧如何零成本消费
  - frontmatter 角色字段是配置派生还是继续由 push 路径写入
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 依据 HEAD 3a772daac 复核，§A 从「接 config 真源」重定界为「入口去重 + 平台清单配置化」
  - verdict: pass
- promoted_issue_id: I-20261212T045433Z-A
- promoted_issue_path: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/issues/I-20261212T045433Z-A.md
- session_refs: []

## C-20261212T045433Z-B: §B adapter 全路径角色化（写 + 读 + claim 集合一致）

- candidate_format_version: v2
- title: 写路径单一 target resolver、读路径 primary-first、claim/status/release 同一集合
- status: promoted
- design_verdict: 设计不完整
- milestone: M-20261212T045433Z-A
- anchor_refs: sync/platform_roles.py「intake - issue entry only: read + best-effort write, NEVER a fact source」；test-platform-capability-roles.py AT-002/AT-003；platform-adapter.py:1706/1750/1938/2024/2967/2999
- decision_reason: adapter 是唯一平台 I/O 实现，其内部路径必须与 reconcile() 的 role-based 语义一致；否则 intake 仍会被写入、被当作事实源、被当作阻塞源
- next_action: 已物化为 I-20261212T045433Z-B 并完成 RED→DEV→GREEN；等待 pr-review / pr-merge 收口
- revisit_trigger: 若 IL2577（PR doing 生命周期）或 IL256Y（doing label API）先落地并改变 claim 集合语义，则复核本 candidate 的 claim 部分
- acceptance_criteria:
  - 写路径全部经单一 target resolver：create_pr(:2851)、pr_create_with_claim(:2855)、add_comment(:2291)、close_dropped(:2145)、close_issue_by_raw_key(:2259)、close_local_id/_close_from_truth(:2722)、close_local_ids(:2794)、create_discussion(:3235)、close_discussion(:3257)、_comment_via_local_issue(:3268)、delete_comment(:3292)、set_assignee/check_and_claim_assignee(:2828/:2832)
  - CLI issue-write-one(:3829) 不得按平台名绕过角色过滤；intake 永不 create / PR / 推代码 / 认领
  - intake 仅对已存在副本做 best-effort 镜像，失败记 debt，永不硬失败
  - 读路径 primary-first：search_raw_issue(:2329)、discover_raw_replicas(:2605)、_resolve_issue_state(:3326)、pull_raw_issue(:3393) 默认 preferred=primary，assignee 写入只对主仓
  - find_prs_by_raw_key(:2967) 与 pr_open_check(:2999)：intake 结果只能作观测/回退提示，不得满足 PR 门禁或跨平台重复判定（IL292B / IL1ZCB）
  - doing_status(:1938) 的 holders 与 _claim_platforms 集合一致；wt_claim_decision(:2024) 不得被 intake 上的 doing 阻塞；凡能判定的阻塞源必须存在可释放路径（IL259A）
  - intake 降级必须显式并留 receipt / debt，不得静默；primary 不可读仍 fail-closed
  - 真实链路回归：intake 零 create / 零 PR / 零 claim / 零事实判定
- promotion_gate: 上述验收全部 RED→GREEN，且不改变 legacy（未声明角色）项目的行为
- open_questions:
  - PR 标签写入抽象是否在本 candidate 落（与 IL2577 的边界）
  - intake 降级是否允许用于「读事实」还是仅用于「观测」
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 逐条核对 HEAD 3a772daac 的写/读路径行号，剔除已被 I-20261211T080723Z-A/I-20261211T144856Z-A 覆盖的项
  - verdict: pass
- promoted_issue_id: I-20261212T045433Z-B
- promoted_issue_path: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/issues/I-20261212T045433Z-B.md
- session_refs: []

## C-20261212T045433Z-C: §C 平台 I/O 收敛到 adapter + 角色接线

- candidate_format_version: v2
- title: issue-sync 家族与 guarded 脚本停止直连平台，代码分发与远端分支删除按角色
- status: promoted
- design_verdict: 设计不完整
- milestone: M-20261212T045433Z-A
- anchor_refs: platform-adapter.py:3818-3819「so no shell script calls `gh`/`gitee-issue.py` for a write」；raw-issue-pull:132-141；bin/issue-sync.d/cmd-create.sh；worktree/wt-close:1405-1448
- decision_reason: 平台 I/O 多通道使角色与门禁都可被绕过；本会话已实测 pull 阶段在 intake 新建 issue #5504
- next_action: 已物化为 I-20261212T045433Z-C 并完成 RED→DEV→GREEN；等待 pr-review / pr-merge 收口
- revisit_trigger: 若 issue-sync 家族被整体重写（issue-sync-entrypoint / issue-sync-modules），则复核本 candidate 的落点
- acceptance_criteria:
  - bin/issue-sync 家族不再直连平台：cmd-close.sh:78,80（gh issue list）、lib-platform.sh:8（gh repo view）、lib-platform.sh:104,228（gitee-issue.py）、bin/issue-sync:170-171 仓库判定改读配置角色
  - cmd-create.sh 不得在 intake 新建 issue；raw-issue-pull:132-141 的无条件 issue-sync create 改为角色感知（intake 无副本时不得 create）
  - issue-sync-batch.py:112 的硬编码 primary_platform: github 与 issue-sync-bootstrap 的 issue-write-one github delete 收敛到角色
  - adapter 外直连点清零：bin/gitee-issue、runtime/freely:23259,23262、pr-merge-guarded:433,445,1021,1132、pr-review-guarded:168
  - wt-close:1405-1448 只在角色允许的远端删分支；wt-close:1796-1840 的 legacy git push origin develop:develop 按角色收敛
  - .githooks/bin/{gh,git} shim：可移植路径 + 拦截清单覆盖 gh issue create/comment/list、gh api、gh pr list，文案改为角色语义
  - 代码分发回归：intake 远端零代码写入、零分支删除（guarded_pr_update 已 primary-only，保留并加守卫）
- promotion_gate: 上述验收全部 RED→GREEN，且真实链路实测 intake 零 create / 零代码写入 / 零分支删除
- open_questions:
  - shim 是继续放在 .githooks/bin 还是改为 adapter-only 强制（后者更彻底但改动面大）
  - wt-close 远端分支删除的「角色允许」是否包含 CI 平台
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 复核 HEAD 3a772daac 的直连点清单，并用本会话 intake 新建 #5504 作为可复跑证据
  - verdict: pass
- promoted_issue_id: I-20261212T045433Z-C
- promoted_issue_path: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/issues/I-20261212T045433Z-C.md
- session_refs: []

## C-20261212T045433Z-D: §D CI 角色行为

- candidate_format_version: v2
- title: adapter 增加 ci 角色消费者，ci_required 真实生效，pr-merge CI 判定走 adapter
- status: promoted
- design_verdict: 设计不完整
- milestone: M-20261212T045433Z-A
- anchor_refs: sync/platform_roles.py「ci - capability role: receives branch pushes to trigger Actions」；platform-roles.sh freely_ci_branch_push_best_effort；I-20261207T072749Z-A verification/tasks.md A10b
- decision_reason: CI 角色只有 shell 侧一个消费者，ci_required 未接线，pr-merge 的 CI 判定硬编码 GitHub，使角色配置无法生效
- next_action: 已物化为 I-20261212T045433Z-D 并完成 RED→DEV→GREEN；等待 pr-review / pr-merge 收口
- revisit_trigger: 若 §A 的配置键 upsert 或 §C 的 pr-merge 改造改变落点，则复核本 candidate
- acceptance_criteria:
  - adapter 提供 ci 角色消费者，可按配置平台查询 check-run（现状 list_ci_checks 无角色接线）
  - ci_required=0 与 =1 都真实生效：1 = 等待 check run 成功才允许合并（需定义等待上限与失败降级），0 = 只留证据/待办
  - pr-merge 的 CI 判定改走 adapter（替换 pr-merge-guarded:433,445 的 gh api）
  - 与 §A3 的配置键接线；本仓 .freely/config.toml 当前无 CI 键，未配置时行为不变
- promotion_gate: 上述验收全部 RED→GREEN，且 ci_required=0/1 两条路径都有可复跑证据
- open_questions:
  - ci_required=1 的等待上限与失败降级策略（阻断 vs 记 debt）
  - CI 平台不可达时是否允许 primary-only 合并
- acceptance_reviews:
  - reviewer: self-B1
  - mode: plan-subagent
  - summary: 确认 CI 角色当前只有 shell 消费者、adapter 侧无接线，pr-merge 判定硬编码 GitHub
  - verdict: pass
- promoted_issue_id: I-20261212T045433Z-D
- promoted_issue_path: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/issues/I-20261212T045433Z-D.md
- session_refs: []
