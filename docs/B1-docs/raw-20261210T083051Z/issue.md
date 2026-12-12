---
schema_version: '1'
local_id: raw-20261210T083051Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IL1WLV
    url: https://gitee.com/zhaoquan/freely/issues/IL1WLV
    synced_at: ''
  github:
    issue_id: '5280'
    url: https://github.com/chatterzhao/freely/issues/5280
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:30:52Z'
updated_at: '2026-12-12T12:21:24+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-12T04:25:00Z'
closeout_note: 'duplicate-of Gitee IL037W / IL067X（均 OPEN，见 dry-run.json）；本工位不重复实现，证据已留 brainstorms.md §0 与双平台 comment'
severity: P2
---

# fix: init 平台探测在 GitHub 上必然误报 SSH 失败（set -o pipefail + ssh -T 退出码），且自动接受 host

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**duplicate-of Gitee IL037W / IL067X（均为 OPEN，尚未 absorbed）；且初版低估了误报的确定性。**

## 先例

- Gitee `IL037W`：「fix: [HTTPS+token 开头] init 平台检查只走 SSH，误报 unreachable」
- Gitee `IL067X`：「freely init 应探测多传输(SSH/HTTPS+token/gh)」
- 两者在 `docs/B2-docs/platform/b0-platform-issue-broad-search/raw-20261208T063451Z/verification/test-evidence/dry-run.json` 中均为 `state: OPEN`。
- 另见 `docs/B1-docs/raw-20261208T163522Z/issue.md:37,119`（GH #5163，平台凭据/传输探测）。

## 行号更正与机制强化

探测在 `freely:21428-21449`（初版写 21427-21448）。

**初版说「GitHub 的 `ssh -T` 认证成功也返回非 0」—— 实际比这更确定**：脚本头部 `freely:27` 设了 `set -euo pipefail`，而 `freely:21432` 是

```bash
ssh -T ... 2>&1 | grep -qE "successfully authenticated|Permission denied"
```

`pipefail` 下管道返回 `ssh` 的退出码。GitHub 的 `ssh -T` 认证成功时**不分配 shell**、只打印 `Hi <user>! You've successfully authenticated` 并以 1 退出 —— 于是即便 `grep` 命中，管道仍返回 1。**这是必然误报，不是概率问题。**

## 其余确认项

- `StrictHostKeyChecking=no` 在 `freely:21432` 与 `:21440`，会自动接受并写入未知 host key。
- `freely:21444` 用 `git remote get-url origin` 构造 gitee 的 ls-remote 路径 —— **不管被探测的是哪个平台**。origin 是 github 时，gitee 检查实际探测的是 github 仓库。

## 实测

SSH push 对 GitHub 与 Gitee 都正常，init 仍两次报：

```
[WARN] github: SSH key check failed — run: ssh -T git@github.com
[WARN] gitee: repo reachability check failed — verify the repo exists and SSH access is configured
```

## 修复方向

1. GitHub 的 `ssh -T` 以**输出内容**判定（含 `successfully authenticated`），不要用管道退出码；或在管道后显式取 `grep` 的状态。
2. 每个平台用**该平台自己的 remote URL** 构造探测路径。
3. 探测多传输（SSH / HTTPS+token / `gh`），与 IL067X 对齐。
4. 去掉 `StrictHostKeyChecking=no`，或至少显式提示用户。

## 建议 severity

维持 P2（用户被引导排查不存在的问题，但不阻断 init）。

> **Freely 治理**：这是 raw issue `raw-20261210T083051Z`。实现前请用 `wt-create --raw-key 20261210T083051Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
