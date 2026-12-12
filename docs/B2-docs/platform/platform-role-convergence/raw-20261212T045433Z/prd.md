# PRD: 仓库平台角色落地收敛 umbrella（raw-20261212T045433Z）

- raw_key: 20261212T045433Z
- milestone: M-20261212T045433Z-A
- owner_issues: I-20261212T045433Z-A / -B / -C / -D
- baseline: develop@3a772daac
- decision: B1 Option B（契约一次定界，实现按 §A →（§B ∥ §C）→ §D 分片）

## Goal

把已经落地的「平台角色契约」贯彻到所有读写与分发链路，使主仓（primary）成为唯一事实源、intake 永不成为事实源或阻塞源、代码只发到 primary、CI 角色可消费。共享不变量在 B1 一次写清，四个 I-* 分片只实现、不重新解释契约，避免中间态出现两套写路径与兼容层。

## Why Now

角色语义（`primary` / `intake` / `ci`）与 config 真源接线已分别由 `I-20261207T072749Z-A`、`I-20261211T080723Z-A`、`I-20261211T144856Z-A` 落地，但覆盖不完整：

- 同一职责仍有多份实现（config→roles 合并、平台清单字面量、issue id 形状推断）。
- adapter 的 14+ 处写/读路径仍遍历全部 handler 或按配置顺序取平台，intake 仍可被写入、被当事实源、被当阻塞源。
- 平台 I/O 仍有 6 类直连通道（`gh` / `gitee-issue.py` / 裸 `git push`），可绕过角色与门禁。
- CI 角色只有 shell 侧一个消费者，`ci_required` 未接线，pr-merge 的 CI 判定硬编码 GitHub。

现场可复跑证据：在角色模式（primary=gitee / intake=github）下 `wt-create` 的 pull 阶段在 intake 新建 issue #5504；`search-all` 报 `github: ok` 但对已知 OPEN 的 #5504 零命中。

## Product Surface

| 面 | 触达位置 | 本轮动作 |
|---|---|---|
| 角色解析 | `sync/platform_roles.py`、`platform-adapter.py role_env_with_config`、`raw-reconciliation-gate.py`、`runtime/platform-roles.sh`、`worktree/pr-merge-guarded` | 去重到单一入口 + fail-closed（§A） |
| 平台清单 | adapter handler 注册表、`lib/common.sh`、credentials、issue-adopt、meta_scaffold、credentials-setup、discussion_events、task-lifecycle-scan | 去硬编码，注册表为唯一实现点（§A） |
| adapter 写/读 | `platform-adapter.py` 各 create/update/close/comment/assignee/PR/check 函数、CLI `issue-write-one` | 写经单一 target resolver，读 primary-first（§B） |
| 平台 I/O | `bin/issue-sync*` 家族、`bin/gitee-issue`、`runtime/freely` 崩溃上报、`wt-close`、`pr-merge/pr-review` 的 gh 调用、`.githooks/bin` shim | I/O 收敛到 adapter + 按角色分发（§C） |
| CI 角色 | adapter `list_ci_checks`、`pr-merge-guarded`、`freely init` 配置 upsert、`.freely/config.toml` | 增加消费者、`ci_required` 双取值生效（§D） |
| 治理文档 | `docs/milestones.md`、`docs/B2-docs/**`、`docs/epics-map.svg` | I-* 物化与索引对齐（本 B2 阶段） |

## Non-Goals

- 不重议角色语义（归 `I-20261207T072749Z-A` / `platform/capability-roles-primary-authority`）。
- 不重复实现已完成的 config 真源接线、PR plan 角色化、副本门禁 role-based 分支。
- 不并入 `raw-20261211T170441Z`（IL296C，文档/LAWS「双平台」独立前置）。
- 不改 doing 标签语义（归 IL2577 / IL256Y / IL28N6）。
- 不改 issue-sync 命令契约与 workspace skill 定义；只改角色与 I/O 通道。
- 不在 test-pre-merge 工位直接开发；测试同步用 merge（首选）或 cherry-pick。

## Non-Negotiables

1. 写：required = primary；intake 仅对已存在副本 best-effort 镜像，失败记 debt，永不硬失败；intake 永不 create / PR / 推代码 / 认领。
2. 读：primary-first；intake 仅在主仓不可读时显式降级并留 receipt / debt；阻塞判定（claim / assignee / state / PR 门禁）只取 primary。
3. 代码分发：primary only；CI 走 best-effort；intake 永不收代码；远端分支删除只作用于角色允许的远端。
4. 平台 I/O 单通道：`sync/platform-adapter.py` 是唯一平台读写实现。
5. fail-closed：配置声明了 primary 但解析失败或不在 configured 集合时必须报错，禁止静默退回「所有平台皆权威」。
6. 未声明角色的项目保持 legacy 行为不变（零回归）。
7. 回归守卫用真实命令链路，不靠 env 注入：intake 零 create / 零 PR / 零代码写入 / 零分支删除 / 零 claim / 零事实判定。
8. 源码级守卫：全仓不得出现第二处角色解析实现、平台清单字面量不得出现在逻辑层。

## Context Pack

- 当前生效真源：`platform_roles.resolve_roles()`；`platform-adapter.role_env_with_config()`（config 基线 + env 显式覆盖）；`raw_reconciliation.reconcile(primary, intake)`。
- 已落地（不得重复）：adapter 4 处 `resolve_roles` 全走 `role_env_with_config()`；`guarded_pr_update` 已 primary-only；`_issue_write_targets` / `_claim_platforms` 已 role-aware；gate 以 config.toml 为基线。
- 自我纠正（B1）：`detect_repo_platform_roles()` 只在 `freely init` 且未配置角色时播种，不是运行期第二真源；`release_doing(for_close=True)` 扫全部 configured 是有意设计（清理 intake 残留）。
- 冲突判据：`raw-20261210T135411Z` 方案第 1 条「任一配置平台 OPEN PR 即满足」与角色契约冲突，以契约为准（PR 门禁事实只取 primary）。
- 测试入口：`docs/system/workspace/scripts/tests/test-platform-capability-roles.py`（AT-002/AT-003/AT-005），`test-lane` / `freely test-lane` 为受控测试通道。
- 证据目录：`docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/`。

## Decomposition Tree

```
M-20261212T045433Z-A（共享契约：§0 不变量 1–7，B1 一次定界）
├── I-A §A 解析入口去重 + 平台清单配置化 + 配置键完整 + fail-closed
│   └── 其他三片依赖它的角色入口与配置键
├── I-B §B adapter 写路径单一 resolver + 读路径 primary-first + claim/status/release 同集合
│   └── 与 §C 并行；依赖 §A 的入口
├── I-C §C issue-sync 家族与 guarded 脚本停直连 + 代码分发/删分支按角色
│   └── 与 §B 并行；依赖 §A 的入口
└── I-D §D adapter ci 消费者 + ci_required 双取值 + pr-merge 判定走 adapter
    └── 依赖 §A 的配置键、§C 的 adapter 通道
```

## Prototype Path

最小验证原型先落在 §A：在测试工位写一个 source-level 扫描脚本 + 一个单元测试，证明「全仓只有一处 config→roles 合并实现」与「fail-closed」在 RED 阶段失败、实现后 GREEN；同时用不导出角色 env 的真实命令链路证明 legacy 行为不变。§B/§C/§D 的原型分别是一条真实命令链路（intake 零写入 / 零直连 / ci_required=1 阻断），先写断言再实现。

## Eval Plan

| 面 | environment | evidence | failure signal | failure handling / replay |
|---|---|---|---|---|
| unit | feature-local（Python 3.11+） | 角色解析/清单/target resolver 的 pytest 输出 | 断言失败或有第二实现 | 回 feature 工位修，重跑 RED→GREEN |
| pre-merge smoke | test-pre-merge-* | source-level 扫描零命中 + test-lane 绿 | 扫描命中直连/字面量 | 与 dev 内容不符则先 merge 同步 |
| integration | test-pre-merge-* | adapter + gate + issue-sync 家族协作日志 | intake 出现 create/claim/PR/代码写入 | 停测、回 dev 修复 |
| end-to-end | test-pre-merge-* → develop merge chain | 真实 `wt-create` / `pr-create-guarded` / `pr-merge-guarded` 链路 | intake 新建 issue、PR 落在 intake、门禁被 intake 阻塞 | 丢弃 test batch，回 dev 修，重新 merge |
| real-environment | 主仓 gitee + intake github 的只读观测 | `fetch` / `search-all` / `doing-status` 实跑 | intake 搜索 ok≠命中仍被当事实 | 记录 debt/receipt，不作事实判定 |
| post-merge integration | develop（受保护验证工位） | guarded merge receipts | merge gate 失败 | 回 feature worktree 修，补合并 PR |
| post-merge dogfood | develop | 打包版能开发 Freely 自己 | 自举失败 | 回 feature worktree 修，补合并 PR |

## Execution Slices

1. **I-A**（先落）：单一解析入口、平台清单去字面量、四配置键 upsert、fail-closed、源码守卫、frontmatter 冲突判定。
2. **I-B**（§A 后并行）：写路径全经 resolver、读路径 primary-first、claim/status/release 同集合、真实链路零 intake 事实判定。
3. **I-C**（§A 后并行）：issue-sync 家族与 guarded 脚本停直连、代码分发与删分支按角色、shim 拦截清单。
4. **I-D**（最后）：adapter ci 消费者、ci_required=0/1 双路径、pr-merge 走 adapter。

每片独立 RED→dev→GREEN→PR-create→review→merge→wt-close；absorbed 清单一律在 B2 物化 I-* 后由 `freely issue-sync promote-finalize` 逐个收口，不得提前或只改 frontmatter。

## Revisit Triggers

- `platform-roles.sh` 或 gate 改为统一调用 adapter 的角色入口 → 复核 §A 验收范围。
- 配置新增第三个平台 → 探测/凭据/scan/issue-adopt/scaffold 不得失败或误判。
- IL2577（PR doing 生命周期）或 IL256Y（doing label API）先落地改变 claim 集合语义 → 复核 §B claim 部分。
- issue-sync 家族被整体重写 → 复核 §C 落点。
- §A 配置键 upsert 或 §C pr-merge 改造改变落点 → 复核 §D。
- §C3 落地后 intake 不再收代码 → 复核 IL260A「双平台 develop 同步」前提。

## Dev-Loop Handoff

- 下一跳：`freely-test-RED-execution` → `freely-dev-loop-execution` → `freely-test-execution`。
- 必读：`docs/B1-docs/raw-20261212T045433Z/brainstorms.md`（共享不变量 1–7 + 矛盾清单）、本目录 `verification/pre-tests.md`、`verification/tasks.md`、`code-reviews/implementation-decision-note.md`。
- 分片顺序：先 I-A，I-B 与 I-C 可并行，I-D 最后；每片红灯确认后才写实现代码。
- 测试工位：`test-pre-merge-20261212T045433Z-platform-role-convergence`；dev↔test 同步用 merge（首选）或 cherry-pick。
- 门禁：cross-platform gate（Windows / shim 路径）、pretests-gate、governance-merge-gate；任何 bypass 禁止。
