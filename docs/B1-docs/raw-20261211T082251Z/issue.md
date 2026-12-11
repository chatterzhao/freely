---
schema_version: '1'
local_id: raw-20261211T082251Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T082251Z-A
platform_ids:
  gitee:
    issue_id: IL260T
    url: https://gitee.com/zhaoquan/freely/issues/IL260T
    synced_at: ''
  github:
    issue_id: '5427'
    url: https://github.com/chatterzhao/freely/issues/5427
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T08:22:54Z'
updated_at: '2026-12-11T18:30:29+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T10:40:00Z'
closeout_note: ''
severity: P2
---

# fix: pr-merge review verdict and PR close are hardcoded to github

<!-- workflow_kind: fix -->

## 现象
`pr-merge-guarded` 里多处平台相关逻辑硬编码 github，在本仓 `FREELY_PRIMARY_PLATFORM=gitee` / `FREELY_INTAKE_PLATFORMS=github` 的角色配置下会误判：

1. review verdict 的远端回退硬编码 github：本地找不到 `pr-review-raw-<key>.md` 时，只 `git fetch github` 并从 `refs/remotes/github/$source_branch` 读（:944-951）。角色模式下 review 文档推送到权威平台（主仓），新设备上的合并者会读到「PR review missing. Run pr-review-guarded first.」（:952）——**假阻塞**；反过来若 intake 上留有更早的 verdict 副本，还可能读到与当前 PR head 不对应的旧结论——**假放行**。
2. PR 存在性门禁有 GitHub-only 回退：适配层 `pr-open-check` 不可用或没找到时，用 `gh pr list --head ... --state OPEN` 兜底（:928-933）。
3. 合并前记录 PR 号同样用 `gh pr list`（:1031-1034），合并后关闭 PR 硬编码 `close-pr github`（:1129）。
4. `_sync_prs_across_platforms()` 按"平台名 != github"遍历全部 configured 平台去关 PR（:588-611）——按名字而不是按角色；角色模式下入口仓根本不该有 PR，却仍会被访问（网络抖动时产生噪音与无意义失败）。

## 期望
1. verdict 读取按角色解析权威 remote（主仓优先；入口仓不得作为事实源），并校验 verdict 对应当前 PR head（新鲜度），避免读到陈旧结论。
2. PR 存在性 / PR 号 / 关闭 PR 统一走适配层的角色感知真源；不得保留 GitHub-only 回退作为"找不到就退而求其次"的路径（适配层不可用时应 fail-closed 或明确诊断）。
3. 关闭 PR 按角色：只关权威平台上的 PR；入口仓不参与 PR 生命周期。
4. 回归：primary=gitee / intake=github 时，跨设备合并能读到主仓 verdict；intake 上不存在 PR 时不产生任何访问失败噪音。

## 边界
- 不放宽门禁；不改变"必须存在字面 pass verdict 才允许合并"的规则。
- 适配层角色只读 env 的根因见 raw-20261211T080723Z；本 raw 只修 pr-merge-guarded 侧的硬编码与回退。
- 缺工位时门禁被静默跳过的问题见 raw-20261211T082103Z。

## 证据
- docs/system/workspace/scripts/worktree/pr-merge-guarded:944-952（verdict 远端回退硬编码 github + 缺失即 exit 1）。
- docs/system/workspace/scripts/worktree/pr-merge-guarded:928-934（gh pr list 回退）。
- docs/system/workspace/scripts/worktree/pr-merge-guarded:1031-1034、:1129（PR 号与 close-pr github）。
- docs/system/workspace/scripts/worktree/pr-merge-guarded:588-611（按平台名跳过 github，遍历其余全部平台）。
- .freely/config.toml：FREELY_PRIMARY_PLATFORM=gitee、FREELY_INTAKE_PLATFORMS=github。

> **Freely 治理**：这是 raw issue `raw-20261211T082251Z`。实现前请用 `wt-create --raw-key 20261211T082251Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
