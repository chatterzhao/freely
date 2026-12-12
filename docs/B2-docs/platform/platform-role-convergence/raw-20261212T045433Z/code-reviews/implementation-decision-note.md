# Implementation Decision Note — raw-20261212T045433Z

- issue_id: I-20261212T045433Z-A
- issue_path: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/issues/I-20261212T045433Z-A.md
- related_issues: I-20261212T045433Z-B, I-20261212T045433Z-C, I-20261212T045433Z-D

## Implementation Decision Note

- decision: 采用 B1 的 Option B——共享不变量（primary-only 事实、intake 永不作事实源、代码只发 primary、平台 I/O 单通道、fail-closed、legacy 零回归）一次定界，实现按 §A（解析入口去重 + 平台清单配置化 + 配置键完整 + fail-closed）→（§B adapter 全路径角色化 ∥ §C 平台 I/O 收敛）→ §D（CI 角色行为）四个 I-* 分片落地；每片独立 RED→dev→GREEN→PR。
- why_this: 兼容负担来自共享不变量被拆开——若角色解析先落、adapter 后落，中间态必须同时支持有角色/无角色两套写路径与事实判定。契约一次写清、实现分片，既避免中间态双写，又保留 §B/§C 并行与每片独立回滚；且 B1 复核已确认 config 真源接线、PR plan 角色化、副本门禁 role-based 分支均已完成，重做只会制造第二真源。
- alternatives_considered: ① 单 candidate 一次落地全部 §A–§D——契约与实现一次闭合，但改动面跨 adapter/issue-sync/worktree/runtime/guard shim，单 PR 无法评审与回滚，§D 依赖 §A 配置键、§B/§C 可并行却被强行串行；② 只做 §A——最小改动，但不改变任何用户可见行为，无法验证 intake 零写入不变量，重复实现风险仍在；③ 按字面实现 IL1ZCB「任一配置平台 OPEN PR 即满足」与 IL28NH「intake 缺副本即拒绝编辑」——会把 intake 变回事实源/阻塞源，与角色契约直接冲突，已按契约纠正。
- boundary_non_goals: 不重议角色语义（归 I-20261207T072749Z-A）；不重复实现 I-20261211T080723Z-A（config 真源）与 I-20261211T144856Z-A（PR plan 角色化）；不并入 IL296C（文档/LAWS「双平台」独立前置）；不改 doing 标签语义（IL2577/IL256Y/IL28N6）；不改 issue-sync 命令契约与 skill 定义；不在 test-pre-merge 工位原创开发；不使用任何门禁绕过。
- residual_risk: ① 平台字面量与直连点分布在 runtime 单体的多处，源码级扫描需维护白名单（handler 注册表、测试、文档），新增平台时须同步更新；② §B/§C 并行时若各自加兼容层会破坏「中间态不允许两套写路径」，靠真实链路回归守卫拦截；③ `ci_required=1` 的等待上限与失败降级需在 §D 内明确定义，未配置 CI 键时保持 legacy；④ absorbed 清单 13 条必须在 I-* 物化后逐个 `freely issue-sync promote-finalize`，无凭证时记 sync-debt，不得只改 frontmatter；⑤ Windows 下 `.githooks/bin` shim 路径可移植性需过 cross-platform gate。
