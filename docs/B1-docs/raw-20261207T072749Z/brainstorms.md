---
b1_id: B1-20261207T072749Z
phase_state: completed
source_raw: raw-20261207T072749Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL10QM
produced_candidate: C-20261207T072749Z-A
created_at: 2026-12-07
---

# B1_IBM: 平台模型从「强一致多平台」改为「主仓权威 + 次仓只做 issue 入口」

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（搜 `docs/` `bin/` `.freely/`）:
  - **配置族**：`FREELY_REPO_PLATFORMS` / `configured_platforms` / `available_platforms` / `primary_platform` → `sync/platform-adapter.py:1084-1099`、`templates/config.toml.example:221-226`、`contracts/config/schema.yaml:349-354`、`.freely/config.toml:35`、raw frontmatter `primary_platform`（`raw_metadata_contract.py:23,85,100,134`）
  - **读/门禁族**：`raw-reconciliation-gate` / `allow_degraded` / `degraded` / `unknown` / `content_diverged` / `verify-local-id` → `lifecycle/raw-reconciliation-gate.py:83-96,140`、`lifecycle/raw_reconciliation.py:218-305`、`worktree/worktree-common.sh:339-376`、`sync/replica_guard.py:26-57`
  - **写/推送族**：`guarded_pr_update` / `plan_platform_updates` / `aggregate_results` / `_push_source_branch_to_all_remotes` / `issue-sync batch` / `claim_doing` → `sync/platform-adapter.py:1138-1209,1394-1408,1716-1736`、`sync/pr_lifecycle.py:62-133`、`worktree/pr-merge-guarded:406-420,518-543,621-634`、`worktree/wt-close:1075-1107,1329-1370,1718-1745`、`bin/issue-sync.d/cmd-{create,update,close,batch}.sh`
  - **债务/调度族**：`sync-debt` / `debt` / `ensure-*` / `task-source-scan` / `SCAN_MAX_STALE_MINUTES` → `lifecycle/sync-debt.py:22-148`、`lifecycle/raw_reconciliation.py:290-294`、`worktree/wt-create:394-409`、`runtime/freely:20771-20843,17775-17845`

- 怀疑多份文档: 是。「平台一致性」在本次研究中同时存在四层表述——配置层（只有 `FREELY_REPO_PLATFORMS`）、适配层（`configured_platforms` vs `available_platforms` vs `_handlers()` 三套集合）、门禁层（`allow_degraded` 布尔）、raw 元数据层（`primary_platform` 字段）。只读其中一份必然误判。

- 三类分层表:
  - 当前生效实现: `sync/platform-adapter.py`、`lifecycle/raw_reconciliation.py`、`worktree/pr-merge-guarded`、`worktree/wt-create`（权重：现状）
  - 历史局部文档: `lifecycle/task-lifecycle-scan.bak.py`、`docs/system/workspace/three-loop-capability-lifecycle.md:359-363`（把 pr-create/pr-merge 描述为单 `origin` 远端，已与「遍历所有 remote」的现状不符）（权重：仅背景）
  - 当前权威恢复点: `docs/LAWS.md` 第 4 章（禁止静默降级）、`docs/system/workspace/three-loop-capability-lifecycle.md`（权重：当前真相）

- 矛盾清单:
  1. `three-loop-capability-lifecycle.md:360-362` 写 `git push origin HEAD` / 单远端语义，与 `pr-merge-guarded:518-543` 实际遍历 `git remote` 全集冲突 → 文档已过期。
  2. `raw_metadata_contract` 已有 `primary_platform` 字段，但配置层没有任何 primary 概念，`pull_raw_issue` 只把它当「第一个可读平台」（`platform-adapter.py:2015-2024`）→ 元数据有角色、配置无角色。
  3. `wt-create` 已经用 `--allow-degraded` + 记 debt（`wt-create:394-409`），而 `pr-create/pr-review/pr-merge/wt-close` 走 `worktree-common.sh:339` 不带该参数 → 同一 raw 在不同环节的一致性等级不一致。
  4. `sync-debt.py` 只有 `record|list|clear`，原提案要求的 `retry` 不存在 → 「债务可重放」目前无实现载体。

- 二元决策: **继续**（方向：按 2026-12-07 评论重定为「主仓权威 + 次仓只做 issue 入口」）。不 dropped：原提案的问题陈述（平台耦合阻塞生命周期）经本次代码核实全部成立，无覆盖者 issue。

### 外部锚点（引用原文，至少两类）

- 门禁源码（阻塞判据）: `docs/system/workspace/scripts/lifecycle/raw_reconciliation.py:283-285`
  「`ok = not blocked_by_facts and baseline is not None and (allow_degraded or not unreadable)`；`decision = "block" if blocked_by_facts or baseline is None or (unreadable and not allow_degraded)`」
  → 关键推论：**`baseline is None`（一个可读副本都没有）即使 `--allow-degraded` 也 block**；`--allow-degraded` 只救「部分不可读」。这正是「主仓权威」可以落地的现成语义。
- 门禁调用点: `docs/system/workspace/scripts/worktree/worktree-common.sh:339`
  「`local _gate_args=(--project "$_project" --raw-key "$_raw_key" --require-local)`」
  → 确认未带 `--allow-degraded`；`pr-create-guarded:112` / `pr-review-guarded:195` / `pr-merge-guarded:808` / `wt-close:650` 四个调用方全部继承该 fail-closed 行为。
- 推送门禁: `docs/system/workspace/scripts/worktree/pr-merge-guarded:518-543` `_push_source_branch_to_all_remotes()`
  「`remotes=$(git -C "$wt" remote ...)`；`for remote in $remotes` … `if [[ -n "$failed" ]]; then ... return 1`」
  → 确认「任一远端失败即整条 merge abort」。
- 配置漂移硬失败: `docs/system/workspace/scripts/sync/platform-adapter.py:1723-1736`
  「`configured platforms %s omit platform(s) present in git remotes: %s; refresh .freely/config.toml (FREELY_REPO_PLATFORMS)`」
  → 确认「只要远端存在就必须配置并推送」，无法通过「把次平台从配置里删掉」来停推代码。
- 治理法律（禁止静默降级）: `docs/LAWS.md` 4f / 4g
  「lane 误用应直接失败，而不是静默降级到"能跑就算对"」；「attempt 失败必须写回显式 `push_blocked` truth，不得静默回落成 generic `push_pending`」
  → 约束新模型：入口仓「尽力而为」**必须**留显式待办/债务，禁止表现为成功。
- 既有同类实现: `docs/system/workspace/scripts/lifecycle/sync-debt.py:22-148`（`.freely/state/sync-debt.json`，`record|list|clear`，条目键 `raw_key::platform`）——债务账本已存在，缺的是重放/清扫入口。

### 判定（五选一）

**设计不完整**（不是 bug、不是实现偏差）。

证据：现有多平台模型把「平台集合」当作一个无角色集合，导致四个不同语义被压进同一个布尔：
1. 事实判定（对账 missing/diverged）需要权威源；
2. 代码分发（push/PR/merge）需要单一权威远端；
3. 入口发现（外部在次平台提的 issue）需要「可读但非权威」；
4. 尽力同步需要「失败不阻塞但必须留痕」。

用 `allow_degraded: bool` 同时表达这四件事，必然出现「wt-create 已放行、pr-create 仍 block」（现状矛盾 3）这类不一致。原提案（primary + mirrors + sync-debt + strict）试图在**同一个角色集合**上加分级，仍然要求次仓持有副本与代码，没有解决「次仓到底为什么要存在」这个前提问题。

### 与既有断言的冲突

**有**。冲突点：现有一致性断言要求「每个已配置平台都 `equal` + 有 PR」（`pr_lifecycle.py:109-133`）与「源分支推送到所有 remote」（`pr-merge-guarded:518-543`）。

- 为什么必须冲突：新模型要求次仓**永不**接收代码，这两条断言在次仓存在时必然失败。
- 谁该改：改的是**平台角色模型**（配置层 + 适配层 + 门禁层），不是放宽某一条门禁。`LAWS.md` 4f/4g 禁止的是「静默降级」，不是「显式角色分级」——新模型必须把次仓的未同步状态显式暴露，而不是让它看起来成功。

### 影响面

- 配置：`templates/config.toml.example`、`contracts/config/schema.yaml`、`.freely/config.toml`、`freely init` 生成逻辑
- 适配层：`sync/platform-adapter.py`（`configured_platforms` / `available_platforms` / `_handlers()` 三套集合、`remote_name()` 回退、`search_raw_issue` 静默丢平台）、`sync/pr_lifecycle.py`
- 门禁：`lifecycle/raw-reconciliation-gate.py`、`lifecycle/raw_reconciliation.py`、`worktree/worktree-common.sh`
- 写路径：`bin/issue-sync` + `bin/issue-sync.d/*`（含 `lib-platform.sh:82-86` GitHub 写失败不可检测）
- 推送/合并：`worktree/pr-create-guarded`、`worktree/pr-merge-guarded`（去 all-remotes 循环、去 `github`/`origin` 硬编码）、`wt-close`（去 `github` 权威假设）
- 认领：`claim_doing` / `release_doing`
- 新增：搬运（入口 → 主仓）+ 清扫（定期扫 open issue 补评论并关闭）+ 周期触发宿主
- 文档/技能：`three-loop-capability-lifecycle.md`（现状矛盾 1）、`AGENTS.md` 平台说明、相关 skill

## 0.1 全局适配反思（四问）

- **Q1 类别**: 流程能力 + 生命周期变更（平台角色模型）。不是单纯的治理元数据修复。
- **Q2 职责边界**: 与 `raw-reconciliation-gate`（事实判定）、`pr_lifecycle`（PR 计划）、`sync-debt`（债务账本）共享职责。**最终判定归主仓**：只有主仓的可读性/可写性参与门禁事实；`sync-debt` 从「写失败重放队列」退化为「入口仓待搬运/待关闭清单」。
- **Q3 结构性冲突**: 按原提案字面实现会产生反设计——「mirror 也要保持副本一致」等于「每个平台仍是一个完整副本」，只是把失败延后；`strict` 模式又把它变回今天。若照原提案实现，等于把当前模型重写一遍再套一层开关。**问题定错了层**：真正要定的是「次仓存在的意义」，不是「次仓失败时怎么办」。因此改问题定义：次仓 = issue 入口，不持有代码、不持有副本。
- **Q4 门禁失配**: 现有门禁测的维度是「所有已配置平台一致」；本轮变更的维度是「按角色分级」。不一致 → 必须先改判据模型（引入角色），**不得绕过门禁，也不得就地放宽**。`worktree-common.sh:339` 需要按角色构造参数，而不是简单加 `--allow-degraded`。

## Input

- raw issue `raw-20261207T072749Z`（Gitee IL10QM / GitHub #4953），`phase_state: proposed`，`kind: feature`，`severity: P2`
- 平台评论 1：正文 80 行上限截断后的续写（§3.5–§8）
- 平台评论 2（2026-12-07 15:49，作者 zhaoquan）——**本轮重定界的来源**：
  「主仓外，只用来管理issue。不推代码？……次平台的issue 会确定要做则搬运到主平台，并在评论登记主平台 issue url，然后关闭次平台……写一个脚本对 open的用脚本定期扫了加主平台已经搬运的 issue 到评论，之后关闭……重试和超时即可，不保证成功，不阻塞其他。思考，如果是这样。那上面的那些方法应该思考怎么做，是否直接关闭这个 issue,重新建。」

## Problem

平台集合无角色，导致「一个平台抖动」等价于「整条生命周期不可推进」。代码核实后的六个耦合点：

| # | 耦合点 | 代码证据 | 新模型处置 |
|---|---|---|---|
| 1.1 | 门禁默认 fail-closed | `worktree-common.sh:339` 不带 `--allow-degraded`；`raw_reconciliation.py:283-285` | 门禁只对主仓做事实判定 |
| 1.2 | 不确定性被当成事实 | `platform-adapter.py:1409-1415` `search_raw_issue` 静默丢弃 handler 返回非 dict 的平台，`search <key>` 无法区分「传输失败」与「无匹配」（`wt-create:715` 依赖） | 入口仓读失败必须是 `unknown`，禁止退化为 `missing`（否则会重复搬运） |
| 1.3 | 部分写成功被当成失败 | `cmd-update.sh:52-59` → `partial_failure` → return 1；`pr-merge-guarded:621-634` 非零即 abort；`lib-platform.sh:82-86` 以 `\|\| true; echo ok` 收尾，GitHub 写失败**不可检测** | 生命周期不再写入口仓 |
| 1.4 | 任一远端推送失败即中止 | `pr-merge-guarded:406-420`（develop）、`:518-543`（源分支）遍历所有 remote；`guarded_pr_update` 对「远端存在但未配置」直接 fail-closed（`:1723-1736`） | **直接消除**：入口仓不推代码 |
| 1.5 | 不可读即不能证明关闭 | `wt-close:1075-1107`（`verify-local-id` rc=1 → 拒绝关闭） | 只证明主仓已关闭；入口仓关闭由清扫脚本异步补 |
| 1.6 | 认领部分成功导致 labels 分叉 | `claim_doing`（`:1138-1186`）对不可读平台只记 degraded，`acquired` 要求零失败 | 只在主仓认领 |
| 1.7 | 远端名硬编码 + 回退陷阱 | `pr-merge-guarded:739-788`、`wt-close:1718-1745` 硬编码 `github`/`origin`；`remote_name()`（`:117-133`）在只剩一个远端时把**任意**平台 handler 映射到它 | 远端解析必须按角色，不能靠「唯一远端」回退 |

## Brainstorm

### Option A: 原提案（primary + 尽力同步 mirrors + sync-debt + strict）

- 做法：保留「每个平台都是完整副本」，引入 primary/mirror 角色与 debt 重放；mirror 读失败降级为 warning，写失败入 debt。
- 优点：改动面最小，门禁已有 `--allow-degraded` 与 `sync-debt.py` 可复用。
- 缺点：mirror 仍持有代码与副本，1.3/1.4/1.5/1.6 只是从「阻塞」变成「延后」；`strict` 模式等于把今天原样恢复，等于两套语义并存；`sync-debt retry` 需要新写一套幂等重放器（issue/label/close/PR/push 五种操作），复杂度和重复建 issue 风险都高。

### Option B: 次仓只做 issue 入口（用户 2026-12-07 评论）

- 做法：主仓权威（issue 事实 + 代码 push + PR + 门禁）；入口仓只读 + 尽力写（评论/关闭），**不推代码、不建 PR、不做副本对账事实**。入口 issue 一旦确定要做 → 搬运到主仓（建主仓 issue），在入口仓评论登记主仓 URL，然后关闭入口 issue；脚本定期扫入口仓 open issue，把「已搬运仍 open」的补评论 + 关闭，重试与超时有上限，失败留痕、不阻塞。
- 优点：**1.3/1.4/1.5/1.6 被结构性消除**（不是延后）；1.1/1.2 收敛为主仓事实判定 + 入口仓 `unknown`；清扫脚本天然幂等（评论 + 关闭，重放前先读真实状态），不需要通用 debt 重放器；原提案 §3.2 表中 push/PR/develop-push/doing 四行整行消失。
- 缺点：需要显式改造推送路径（去 all-remotes 循环、去硬编码远端名、`remote_name()` 角色化）；需要新增搬运/清扫能力与周期触发宿主（仓库当前**没有** OS 级 cron/schtasks，只有 daemon 内的 `while true; sleep N` watcher）；入口仓 issue 与主仓 issue 的身份映射需要幂等键。

### Option C: 折中——次仓仍收代码，但只对 issue 生命周期降级

- 做法：push/PR 保持全平台，仅把 issue 读/写/关闭降级为尽力。
- 缺点：1.4（推送中止）这个实测最痛的点完全没解；且代码与 issue 分属两套一致性等级，状态面难以解释。

## Decision: Option B

理由：

1. 用户的痛点实测集中在 1.4（GitHub push 偶发 `Empty reply`/TLS → merge 中止、本地 develop 未前进、只能整条重跑）。Option B 是唯一**消除**而非延后该失败模式的方案。
2. Option A 的 `strict` 与 Option C 的双等级都会制造「同一 raw 在不同环节一致性等级不同」的第二套语义——这正是现状矛盾 3 的成因。
3. 入口仓的价值是「外部提 issue 的入口」，不是「代码副本」。给它代码副本没有收益，只有故障面。
4. 清扫脚本比通用 debt 重放器简单得多：只有两种操作（评论、关闭），且重放前读真实状态即天然幂等。

### 相对原提案作废的部分

`strict` 全平台一致模式、mirror 副本对账与 `content_diverged` 判定、mirror 写失败的 debt 重放（含 `sync-debt retry`）、doing 双端最终一致、多 primary、mirror 长期不可用自动降级——在新模型下全部不需要：入口仓不再持有副本，也不再接收代码。

### 保留的部分

主仓不可用 → fail-closed（`raw_reconciliation.py:283-285` 的 `baseline is None` 语义正好就是「主仓权威」的现成表达）；入口仓读失败 = `unknown` 绝不当作 `missing`（延续 raw-20261207T055200Z 的修复方向，并推广到全部读原语）；`sync-debt.py` 作为待办账本保留；所有「尽力」必须显式留痕（`LAWS.md` 4f/4g）。

### CI/Actions 研究（人类 2026-12-07 追问：只有 GitHub 有免费 Actions，怎么处理）

**仓库事实（已核实）**

1. 合并路径**不依赖** Actions 成功。`pr-merge-guarded` 走本地 `git merge` + `git push`，从不查询 check status；`.github/workflows/pr-merge-guard.yml:6-12` 的注释明确写「Merges go through the local pr-merge-guarded path (git merge + git push), which does not consult check status」。
2. `_set_governance_check_pass()`（`pr-merge-guarded:296-339`）**只有定义、没有调用点**，是死代码——这一点已被 `raw-20261124T072402Z`（#4675 / IKXMQR，absorbed/closed）记录并按契约改为 fail-closed。因此 `governance/pr-merge-guard` check 永远停在 `in_progress`。
3. Actions 当前承担两件事：
   - `guard` job：创建 `in_progress` check，配合分支保护**禁用 GitHub UI 的 Merge 按钮**（防绕过本地门禁）。
   - `verify` job：在 `ubuntu-latest` 上跑 `tests/test-cross-platform-gate.sh` + `cross-platform-gate.py --changed-only` + `bin/test-all --ci`——这是**目前唯一的 Linux 证据**（本仓在 Windows 开发）。
4. 推论：入口仓停收代码后，(3a) 自然失效（GitHub 上不再有 PR，UI Merge 无从绕过）；(3b) 会**真实丢失**——Linux/跨平台证据没有替代来源。

**行业做法**

- 主流是「分支保护 + required status checks」：CI 不绿不允许合并，等价于把 CI 当硬依赖。
- 也存在「advisory / non-blocking check」的既定模式（check 失败但不阻塞合并），用于非关键流水线。
- 国内网络受限场景的通行解法是 **self-hosted runner**（runner 主动出站长轮询，绕开 push/入站问题），而不是「硬推 GitHub 碰运气」；已知痛点是注册与 checkout 超时。
- Gitee 有自己的流水线能力但免费额度与生态弱于 Actions；「镜像仓 + 另一侧 CI」是常见的双仓形态。

**结论：CI 是能力角色，不是副本角色**

不能把 CI 归进 primary/intake 二元——它既不是事实权威，也不是 issue 入口。因此新增独立角色：

- `FREELY_CI_PLATFORM`：具备 CI 能力的平台；按需接收**分支推送**以触发流水线，与主仓推送解耦（避免把 CI 推送失败重新变成 merge 阻塞）。
- `FREELY_CI_REQUIRED`：`0`（默认）= advisory，结果只作为证据/待办、不阻塞；`1` = 等待 check run 成功后才允许合并（对齐行业 required status checks 默认行为）。
- **本机 dogfood 配置**：primary=gitee、intake=github、ci=github、required=0（网络不友好时 CI 不阻塞）。
- 对 GitHub 网络友好的用户项目：primary/github 皆可，ci=github、required=1 即回到行业标准形态。
- 缺角色配置时由 `freely doctor` / `freely init` 引导补齐，**不静默猜测**（人类明确要求）。
- 遗留风险：Linux 证据在 `required=0` 且网络失败时会缺失——必须显式暴露为待办，不得静默当作通过（`LAWS.md` 4f/4g）。长期解法是补一条本地 Linux 验证路径（WSL/Docker），使跨平台证据不依赖 GitHub。

### 分阶段

- 阶段 1（本 candidate）：角色配置（**opt-in**，未配置即今日语义）+ 代码/推送/PR 只走主仓 + 门禁只对主仓做事实判定 + 认领只走主仓 + 搬运最小形态（primary 缺失 + intake 存在 = `pending_migration`，由 `wt-create` 既有 `issue-sync create` backfill 写 primary）+ 已有 intake 副本的 best-effort `update`/`close` + **CI 角色与等待策略**（解 1.1–1.7）
- 阶段 2（另开 raw）：`freely issue-sweep` 周期清扫（幂等 / 超时 / 可重试 / 不阻塞）+ daemon watcher 宿主
- 阶段 3（另开 raw）：状态面 / `freely doctor` 体检与缺配置引导 / 文档收敛（含修正 `three-loop-capability-lifecycle.md` 的过期单远端描述）

> **CI 角色从阶段 3 提前到阶段 1 的理由（首轮 acceptance review 触发）**：`.github/workflows/pr-merge-guard.yml:44-46` 只监听 `pull_request` 事件。一旦入口仓停收代码，Actions 的 `verify` job（本仓唯一的 Linux 证据）立即失去触发条件。若把 CI 角色留在阶段 3，阶段 1 会**先制造证据缺口再补**。

> **「缺省首个=primary」被否决的理由（首轮 acceptance review 触发）**：`.freely/config.toml:35` 为 `FREELY_REPO_PLATFORMS = "github,gitee"`，按「首个=primary」会静默把本仓推导成 primary=github，与人类决策的 primary=gitee 正好相反。因此角色改为 **opt-in**：未配置 `FREELY_PRIMARY_PLATFORM` 时保持今日语义（所有已配置平台均为权威），只在 guarded 命令 receipt 里给一次性迁移提示。

### 关于「是否直接关闭这个 issue，重新建」

**人类决策（2026-12-07）：不关闭，保留本 raw；先改本地，最后再执行命令同步到平台。**

理由：

1. 问题陈述与 §1 代码证据经本轮核实全部成立，仍是本 issue 的事实基础；`dropped` 的语义是「判定不做 / 前提被推翻 / 已被覆盖」，三者都不成立——本 issue 是**方案重定**，不是撤销。
2. 关闭需要一条完整的 dropped docs-only 收口 lane（工位 + docs-only PR + merge），成本高于保留。
3. 保留 raw key 可以让 2026-12-07 的转向评论与本轮决策留在同一 issue 上；新建 issue 会让讨论串与 `platform_ids` 断链。
4. **先本地后平台**优于先平台：本地 `docs/B1-docs/raw-<key>/issue.md` 是 B1 收敛产物，平台正文是它的投影；先改本地可以避免多次平台写入与反复的 `content_diverged` 窗口，等 B1/B2 定稿后一次性同步。
5. 平台同步的通道是 `freely feedback edit`（在工位内、存在本地 raw 文档时才会保留完整 frontmatter 与正确的 `workflow_kind`）。**注意**：`feedback edit` 在缺少本地 raw 文档时会用 4 字段临时 frontmatter 覆盖平台正文并把 `workflow_kind` 写成 `unknown`（`feedback_edit_discovery.py:render_feedback_edit_issue` + `runtime/freely` 的 `(fix|feature)` 正则），所以绝不能在主仓/无本地文档时执行。

本轮已执行：本地 `issue.md` 正文与 H1 已重写为新模型（保留 frontmatter 与两条 `### comment-platform-*` 镜像评论块，避免破坏评论投影）。**平台正文尚未同步**，因此当前本地与平台处于已知 `content_diverged` 状态，必须在 pr-create 之前完成同步。

## Candidate

- candidate_id: C-20261207T072749Z-A
- status: proposed
- milestone: M-20261207T072749Z-A

### 人类决策（2026-12-07，已确认）

1. **平台角色**：以配置文件为准；缺角色配置时在合适时机引导用户配置，不静默猜测。本机 dogfood：gitee 为主、github 为次；CI 另立角色（见 §CI/Actions 研究）。
2. **raw issue 处置**：不关闭；先改本地，最后再执行命令同步到平台。
3. **搬运触发**：只在 `wt-create` 时自动搬运（入口 issue 被选中开工位即视为「确定要做」）。

### 下一跳

方向已确认，进入 M：产出 `candidates.md`（C-20261207T072749Z-A，v2 格式，含 `design_verdict` / `anchor_refs` / `acceptance_criteria` / `promotion_gate` / `acceptance_reviews`）与 `docs/milestones.md` 的 `M-20261207T072749Z-A` 节点，然后 handoff 到 `freely-doc-B2_IBM-execution`。

**待办提醒**：本地 raw 正文已改写但平台未同步，当前处于已知 `content_diverged`；平台同步（`freely feedback edit`，须在工位内执行）必须在 pr-create 之前完成。
