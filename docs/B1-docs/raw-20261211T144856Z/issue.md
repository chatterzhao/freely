---
schema_version: '1'
local_id: raw-20261211T144856Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T144856Z-A
platform_ids:
  gitee:
    issue_id: IL28PZ
    url: https://gitee.com/zhaoquan/freely/issues/IL28PZ
    synced_at: ''
  github:
    issue_id: '5457'
    url: https://github.com/chatterzhao/freely/issues/5457
    synced_at: '2026-12-11T14:50:04Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T14:48:56Z'
updated_at: '2026-12-11T15:04:12Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: docs/B1-docs/raw-20261211T144856Z/candidates.md#C-20261211T144856Z-A
completed_at: '2026-12-11T14:55:00Z'
closeout_note: ''
severity: P1
---

# fix: pr-create plan 不识别 intake 平台，read-only github 阻断合并

## 根因
按项目配置（.freely/config.toml: gitee primary, github intake；git remote github pushurl=DISABLED_GITHUB_PUSH，仅 GitHub 收 issue），pr-create-guarded 的 plan_platform_updates() 仍对所有 FREELY_REPO_PLATFORMS 一视同仁：只要 github 分支观测失败（git fetch github <branch> 对不存在的分支耗时 >30s）就 fail_closed 阻断整个 plan；即使观测成功，push 阶段仍会尝试 push 到 github 并因 DISABLED_GITHUB_PUSH 失败。对比同一文件 aggregate_results() 已有 role-based mode（raw-20261207T072749Z §1.4：只要求 primary 通过，intake 仅作观测不 gate），plan 阶段缺同样处理。

## 影响
raw-20261211T100443Z 修复已完成 B1/B2/RED/dev/GREEN/review，gitee PR #375 已创建且 dry-run 合并门禁通过，但无法用封装命令把 review commit 推到 gitee 分支，pr-merge-guarded 因读不到远端 review 而拒绝合并。FREELY_REPO_PLATFORMS=gitee 又被平台覆盖校验拒绝（git remotes 仍含 github）。结果是任何按主=gitee/intake=github 配置的仓库都无法走完 PR 生命周期——与用户强制的 remote 策略直接冲突。

## 修复方案
plan_platform_updates() 接受 primary_platform/intake_platforms，与 aggregate_results() 一样只对 primary 强制；intake 平台观测失败记 debt/observation 但不阻断 plan，push 动作只为 primary 生成。另建议 pr-merge-guarded 的 review 查找优先用本地已提交 review 文档（当前只 find CWD 再退回 primary remote）。

> **Freely 治理**：这是 raw issue `raw-20261211T144856Z`。实现前请用 `wt-create --raw-key 20261211T144856Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
