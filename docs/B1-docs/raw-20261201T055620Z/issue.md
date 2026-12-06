---
schema_version: '1'
local_id: raw-20261201T055620Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T055620Z-A
platform_ids:
  github:
    issue_id: '4786'
    url: https://github.com/chatterzhao/freely/issues/4786
    synced_at: ''
  gitee:
    issue_id: IKZ9VK
    url: https://gitee.com/zhaoquan/freely/issues/IKZ9VK
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform-sync/platform-config-drift-guard/raw-20261201T055620Z/issues/I-20261201T055620Z-A.md
last_synced_comment_at:
  github: '2026-12-06T17:29:35Z'
  gitee: '2026-12-06T17:29:35Z'
hash: ''
created_at: '2026-12-01T05:56:21Z'
updated_at: '2026-12-06T17:29:46Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T055620Z-A
source_candidate: ''
completed_at: '2026-12-06T17:29:34Z'
closeout_note: ''
severity: P2
---

# fix: 工位配置固定 gitee，GitHub PR 被静默跳过

workflow_kind: fix

## fix: 工位配置固定 gitee，GitHub PR 被静默跳过

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T055620Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T05:56:21Z |
| updated | 2026-12-01T05:56:21Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T055620Z`。实现前请用 `wt-create --raw-key 20261201T055620Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
raw-20261201T042749Z 收口时 `freely pr-create-guarded` 返回 rc=0、`failed_platforms: []`，但 `platforms` 只有 gitee，GitHub 上没有创建 PR（push 因 origin 双 pushurl 已到达 GitHub）。用户要求双平台（Gitee+GitHub）全部同步，这一步静默缺失。

## 根因
`platform-adapter.py` 的 `configured_platforms()` 优先读 `FREELY_REPO_PLATFORMS` 环境变量，否则读 `$project/.freely/config.toml`。主克隆 `D:/code/my-freely/freely/.freely/config.toml` 为 `github,gitee`，而该 raw 的 worktree `freely-worktrees/fix-raw-20261201T042749Z-wt-close-msys-path/.freely/config.toml` 仍是 `gitee`（.freely/ 为 gitignored 运行时状态，创建工位时冻结，之后主克隆完成 GitHub onboarding 未同步到既有工位）。pr-create 在该工位内运行时读到 gitee-only。

## 影响
- 已配置双平台的仓库在旧工位里静默只做单平台 PR/合并/关闭；返回成功且 failed_platforms 为空，误导性强。
- 换机后重建工位可能再次出现同类漂移。

## 修复建议
1. `configured_platforms()` 在工位缺少/落后于主克隆配置时，按 `git remote` 检测结果与主克隆 `.freely/config.toml` 对齐（或每次 guarded 命令前自动刷新工位配置）。
2. 若检测到的远端平台（如存在 github.com remote）未被纳入 configured_platforms，应当显式报错/警告而不是静默跳过。
3. 补函数级测试：worktree 配置落后时 guarded-pr-update 不得返回全绿。

## 临时处置
本次以 `FREELY_REPO_PLATFORMS=github,gitee` 环境变量重跑 pr-create-guarded，确保双平台 PR 建立。

### comment-20261206T172935Z
- source: system
- event: promote_finalized
- children: ["I-20261201T055620Z-A"]

拆解为以下任务:
1. [I-20261201T055620Z-A](will-be-updated)
