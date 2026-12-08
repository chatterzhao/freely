---
candidate_id: C-20261207T072749Z-A
status: promoted
source_raw: raw-20261207T072749Z
created_at: 2026-12-07
milestone: M-20261207T072749Z-A
---

## C-20261207T072749Z-A: 平台能力角色（primary / intake / ci）与主仓权威

- candidate_format_version: v2
- title: 引入平台能力角色（opt-in），门禁/认领/issue 写/代码分发只认主仓，入口仓与 CI 仓降级为尽力
- status: promoted
- design_verdict: 设计完整（阶段 1 可验证切片）
- anchor_refs: raw_reconciliation.py:283-285（`baseline is None` 即使 allow-degraded 也 block，即「主仓权威」的现成表达）；worktree-common.sh:339（gate 参数不带 `--allow-degraded`）；pr-merge-guarded:518-543（`_push_source_branch_to_all_remotes` 遍历所有 remote，任一失败即 abort）；platform-adapter.py:1723-1736（远端存在但未配置即 fail-closed）；docs/LAWS.md:61-62（4f/4g 禁止静默降级）
- decision_reason: 现状把「事实判定 / 代码分发 / 入口发现 / 尽力同步」四种语义压进同一个无角色平台集合与一个 `allow_degraded` 布尔，导致「wt-create 已放行、pr-create 仍 block」的不一致。原提案（primary + mirrors + debt + strict）仍要求次仓持有副本与代码，只是把失败延后。改为**能力角色**后，1.3/1.4/1.6 被结构性消除而非延后；CI 另立角色以保住唯一的 Linux 证据（`pr-merge-guard.yml` 只在 `pull_request` 事件触发，无 PR 即无 `verify` job）。
- next_action: 进入 B2 物化 I-20261207T072749Z-A：角色配置（opt-in）+ 适配层角色解析 + 门禁/认领/issue 写/推送/收口按角色 + CI best-effort 通道；RED→dev→GREEN。
- revisit_trigger: 若阶段 2（`issue-sweep` 周期清扫 + daemon watcher）或阶段 3（状态面 / doctor 引导 / 文档收敛）需要复用本轮角色 API，则在新 raw 中引用本 candidate 的边界而非重定义。
- acceptance_criteria:
  - **角色为 opt-in**：`FREELY_PRIMARY_PLATFORM` / `FREELY_INTAKE_PLATFORMS` / `FREELY_CI_PLATFORM` / `FREELY_CI_REQUIRED` 全部可选；**未配置 `FREELY_PRIMARY_PLATFORM` 时保持今日语义（所有已配置平台均为权威）**，仅在 guarded 命令 receipt 中输出一次性迁移提示，绝不静默改变行为。
  - **门禁按角色**（已配置 primary 时）：事实判定只来自 primary；intake 读失败 = `unknown`、不阻塞、**不得退化为 `missing`**（含修复 `platform-adapter.py:1409-1415` `search_raw_issue` 静默丢弃非 dict handler 结果的缺陷，`wt-create:715` 依赖它）。
  - **搬运的最小形态**：primary 缺失但 intake 存在 ⇒ 判定为 `pending_migration`（allow + 记 debt），由 `wt-create` 既有的 `issue-sync create` backfill 写 primary 完成搬运；primary 与 intake 皆缺失 ⇒ 仍然 block（主仓权威硬约束不变）。
  - **issue 写按角色**：`create` 只写 primary；对**已存在**的 intake 副本的 `update` / `close` 为 best-effort、非阻塞（避免既有副本被孤立），失败写 sync-debt 并出现在 receipt。
  - **写失败必须可检测**：修复 `bin/issue-sync.d/lib-platform.sh:82-86` 以 `|| true; echo ok` 收尾导致 GitHub 写失败不可检测的缺陷。
  - **认领按角色**：`claim_doing` / `release_doing` 只走 primary。
  - **代码分发按角色**：push / PR / merge / 远端分支删除只走 primary；`pr_lifecycle.py:109-133` `aggregate_results` 按角色判定；`guarded_pr_update` 不再因「远端存在但未配置」fail-closed；`pr-merge-guarded` 移除 all-remotes 循环与 `github`/`origin` 硬编码（`:739-788`）；`wt-close:1718-1745` 移除 `github` 权威假设；`platform-adapter.remote_name()`（`:117-133`）不得用「唯一远端」回退把任意 handler 映射到错误仓库。
  - **收口按角色**：`wt-close:1075-1107` 只对 primary 做关闭证明；intake 未关闭必须显式记为 pending，**不得用 `platform_state: closed` 掩盖**。
  - **CI 通道**：`FREELY_CI_PLATFORM` 配置时，ci 平台接收 best-effort 分支 push + PR 以触发 Actions；`FREELY_CI_REQUIRED=0` 非阻塞、`=1` 阻塞等待 check run 成功（两个取值都必须真实生效，不得只实现其中一个）。
  - **不静默降级**：所有 best-effort 失败必须显式出现在命令 receipt 与 `.freely/state/sync-debt.json`（`LAWS.md` 4f/4g）。
  - **raw 元数据冲突裁决**：raw frontmatter 的必填 `primary_platform`（`raw_metadata_contract.py:22-23,85,134`）与配置层 primary 不一致时，以配置层为准，并在 `issue-sync update` 时回写 + 告警，不得静默保留两套真相。
- promotion_gate: 三种能力的读写语义无歧义且与 §0 判定一致；上述 acceptance_criteria 全部可对象化验证；与 `LAWS.md` 4f/4g 不冲突；未配置角色时回归不变；阶段 2/3 的剩余范围被显式排除且**排除后系统仍可用**（见下）。
- open_questions:
  - 主仓是否允许中途切换？切换时 `local_id` 与 `platform_ids` 如何对账——本轮不做，留后续。
  - ci 平台保留 best-effort PR 是否足以保住 Linux 证据（`verify` job 依赖 `pull_request` 事件）——需在 dev 阶段用真实 Actions run 验证。
- acceptance_reviews:
  - reviewer: independent-acceptance-reviewer
    mode: fresh-process-subagent
    summary: 首轮 review 判 fail。确认 5 条 anchor_refs 与 4 项事实核查全部准确、design_verdict 与 §0 一致；但指出 acceptance_criteria 漏掉 `remote_name()` 回退、`wt-close` 关闭证明、`pr_lifecycle.aggregate_results` 三处影响面；AC#5「CI 非阻塞」与 AC#1 引入的 `FREELY_CI_REQUIRED` 自相矛盾；缺省「首个=primary」会把本仓推导成 primary=github（与人类决策 gitee 相反）；CI 角色从 brainstorm 阶段 3 被静默拉入本轮；最关键的是排除阶段 2 会让 intake-only raw 在 `raw_reconciliation.py:283-284` 硬 block 且无搬运/清扫路径，包括本 candidate 自己的 GitHub #4953。
    verdict: fail
### 复审（2026-12-07，接手后人工 L0）
- reviewer: codebuddy（接手人，人工 L0；ACP fresh-process reviewer 在本机不可用，沿用 GOAL.md 记录的先例）
- verdict: pass（限本轮可验证切片）
- checked: 首轮 5 条修订全部落实；opt-in 缺省语义有 AT-006 回归守卫；主仓不可读 fail-closed 有 AT-005；pending_migration 半状态有 AT-004；入口仓 unknown 不退化 missing 有 AT-002/AT-007。
- scope_note: shell 侧 push/close/CI 通道因本机禁止从 PowerShell 派生 bash 未执行，已在 I-* issue / tasks.md / IDN 中显式标为 pending，不冒充完成。

- promoted_issue_id: I-20261207T072749Z-A
- promoted_issue_path: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/issues/I-20261207T072749Z-A.md
- milestone: M-20261207T072749Z-A
- session_refs: []

### 针对首轮 review 的修订

1. **角色改为 opt-in**（原「缺省首个=primary」会静默把本仓推成 primary=github）。未配置即今日语义 + 一次性提示。
2. **补齐三处遗漏影响面**：`remote_name()` 唯一远端回退、`wt-close` 关闭证明、`pr_lifecycle.aggregate_results`。
3. **修正 AC 自相矛盾**：`FREELY_CI_REQUIRED` 的 `0`/`1` 两个取值都必须真实生效。
4. **显式记录 CI 角色的 re-scope**：brainstorms 原本把 CI 放在阶段 3；因「入口仓停收代码」会立刻使 Actions `verify` job 失去触发条件（`pr-merge-guard.yml:44-46` 只监听 `pull_request`），Linux 证据会在阶段 1 就消失，故 CI 角色提前到本轮。brainstorms 的阶段划分已同步更新。
5. **修复「排除阶段 2 导致半状态」**：
   - intake-only raw 不再硬 block：primary 缺失 + intake 存在 = `pending_migration`（allow + debt），由 wt-create 既有的 `issue-sync create` backfill 写 primary 完成搬运。
   - 既有 intake 副本不被孤立：对已存在副本的 `update`/`close` 保留为 best-effort 非阻塞通道。
   - 因此 `issue-sweep` 只是**周期性补齐**，不是可用性前提。

### 本轮明确排除（另开 raw）

- 阶段 2 剩余：`freely issue-sweep` 周期清扫命令（幂等 / 超时 / 可重试 / 不阻塞）+ daemon watcher 宿主。
- 阶段 3：状态面 / `freely doctor` 角色体检与缺配置引导 / 文档收敛（含修正 `three-loop-capability-lifecycle.md` 的过期单远端描述）。
