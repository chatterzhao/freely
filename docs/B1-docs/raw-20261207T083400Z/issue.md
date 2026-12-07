---
schema_version: '1'
local_id: raw-20261207T083400Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T083400Z-A
platform_ids:
  github:
    issue_id: '4956'
    url: https://github.com/chatterzhao/freely/issues/4956
    synced_at: ''
  gitee:
    issue_id: IL11VV
    url: https://gitee.com/zhaoquan/freely/issues/IL11VV
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/runtime/test-gate-upstream-alignment/raw-20261207T083400Z/issues/I-20261207T083400Z-A.md
last_synced_comment_at:
  github: '2026-12-07T12:59:00Z'
  gitee: '2026-12-07T12:59:00Z'
hash: ''
created_at: '2026-12-07T08:34:00Z'
updated_at: '2026-12-07T13:30:52Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T083400Z-A
source_candidate: docs/B1-docs/raw-20261207T083400Z/candidates.md#C-20261207T083400Z-A
completed_at: '2026-12-07T13:00:00Z'
closeout_note: ''
severity: P1
---

# fix: 跑测试前不检查上游更新与冲突，导致手动合并易丢回退

## 问题

freely 所有"需要跑测试"的入口，执行测试前都不检查上游是否更新、工位是否落后、是否有冲突风险。全靠操作者手动发现并对齐，容易做错导致代码丢失/回退。

## 证据

- `bin/test-gate:58-59`（唯一可信测试执行入口）直接 `(cd worktree && bash -c "$command")`，不检查上游状态。
- `pr-merge-guarded` 只在合并阶段 fetch（`711`），`wt-close` 的 `pretests-retirement-gate` 只做事后证据校验——都不是"跑测试前"的检查。
- 实际发生：raw-20261206T081327Z 收口时，develop 已被并发会话推进 38 个提交且改了 hook 真源；测试工位落后且 projection 漂移。全靠手动 `git merge develop`、手动解 `milestones.md` 冲突、手动重录投影才发现并修复。
- 现有可复用构件：`pr-merge-guarded:265 check_rebase_integrity`（post-rewrite 丢文件 marker + 引导）、`wt-fleet-status`（ahead/behind 状态）、`docs/LAWS.md:75`（派生 worktree 提升前须对齐上游并重新验证）。

## 影响

测试跑在过期代码上 → 证据绑定错误 HEAD → 合并时才暴露冲突或回归 → 若在压力下盲目 `ours`/`theirs` 解冲突，会静默丢弃一方改动，造成回退且难以发现。

## 目标行为

在"每次需要跑测试"的地方（至少 `test-gate run`，以及 pr-merge/wt-close 的证据链入口），执行测试前：

1. **检测**：fetch 权威 develop，计算测试工位相对上游的 ahead/behind；落后或有分叉则 halt，不允许在过期代码上跑测试并产生证据。
2. **引导**：给出精确可操作的对齐命令——按 `LAWS.md:75` 二选一（merge 上游 或 restack/rebase），并说明各自适用条件；不得含糊。
3. **冲突引导**：若有冲突，列出冲突文件，引导"理解式解决"（读懂两边、保留双方、禁止盲目 `ours`/`theirs`、逐文件 `git add`、确认可解析），并指向 `check_rebase_integrity` 防丢文件机制。
4. **重新验证**：对齐后必须重新跑测试绑定新 HEAD，证据链随之更新。

## 明确边界

- 不自动合并、不自动 rebase：上游对齐是不可逆且涉及冲突判断的操作，只检测与引导，由人决策执行。
- 不引入显式 waiver / scope-skipping（已否决）：落后就 halt，不提供"跳过检查"开关。
- 不照搬外部 fork-sync 工具链（本仓库无 `.fork-sync.yml`/`sync-upstream.sh`/upstream remote；且 `LAWS.md:75` 明确允许 rebase，与"never rebase"冲突）。
- 不把长命令超时/CI 串行化纳入本 issue（独立 CI lane）。

## 修复方向

- 在 `test-gate run` 前置一个"上游对齐检查"helper（只读检测 + 引导，fail-closed：落后即非零退出并打印操作指引）。
- 复用 `wt-fleet-status` 的 ahead/behind 计算与 `check_rebase_integrity` 的引导文案风格。
- 配单元/契约测试：落后时拒绝跑测试、对齐后可跑、冲突时给出正确引导。
- 与 `pr-merge-guarded` 的 fail-open 证据门禁修复（raw-20261207T082750Z）相互配合但不合并——两者是独立缺陷。

> **Freely 治理**：这是 raw issue `raw-20261207T083400Z`。实现前请用 `wt-create --raw-key 20261207T083400Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261207T125900Z
- source: system
- event: promote_finalized
- children: ["I-20261207T083400Z-A"]

拆解为以下任务:
1. [I-20261207T083400Z-A](will-be-updated)
