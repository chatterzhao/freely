---
schema_version: '1'
local_id: raw-20261211T014924Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T014924Z-A
platform_ids:
  github:
    issue_id: '5372'
    url: https://github.com/chatterzhao/freely/issues/5372
    synced_at: ''
  gitee:
    issue_id: IL20QI
    url: https://gitee.com/zhaoquan/freely/issues/IL20QI
    synced_at: '2026-12-11T10:28:52Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/git-worktree/merge-guard/raw-20261211T014924Z/issues/I-20261211T014924Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T01:49:24Z'
updated_at: '2026-12-11T15:55:00Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T10:35:00Z'
closeout_note: absorbed into I-20261211T014924Z-A after B1 audit
severity: P2
---

# fix: guarded merge push mislabels non-fast-forward as force

## 现象
多 agent 并发向 develop 推送时，`freely pr-merge-guarded develop <branch>` 已完成本地合并（生成带 trailers 的 merge commit），但随后 `git push develop` 失败：pre-push hook 报 `[HOOK] Push blocked: force push to protected branch 'develop' is forbidden.`，尽管命令并未使用 --force/--force-with-lease。实际原因是远端 develop 在本轮合并期间被其他 agent 推进，本地 behind，push 变成非快进。

## 复现
1. 两个 agent 同时走完 guarded 流程准备合并到 develop。
2. A 执行 pr-merge-guarded：issue-sync + gate 耗时约 90s。
3. 期间 B 合并并推送了另一个 PR 到 develop。
4. A 的 merge commit 生成后 push develop → hook 以 "force push" 拒绝；`develop-push status` 显示 `ahead=7 behind=0 upstream=origin/develop blocked=remote_rejected`（状态基于过期 tracking ref）。
5. 必须 `git fetch` 后 `git reset --hard origin/develop` 丢弃本地 merge commit，再重跑 pr-merge-guarded（本轮重复 3 次才成功）。

## 根因
- pr-merge-guarded 在合并前同步 develop，但 issue-sync + gate 耗时较长，未在执行 push 前重新 fetch/检查快进性。
- pre-push hook 将任何指向受保护分支的非快进 push 一律归类为 "force push"（诊断不准确），未区分「本地 behind 远端」与「真使用 --force」。

## 影响
高峰期合并成功率低；已合并的本地 commit 需 reset 重做；错误诊断误导用户去查 governance gate 而不是 fetch/对齐。

## 期望
1. pr-merge-guarded 在 push develop 前重新 fetch 并校验 behind==0；behind>0 时先受控合并远端 develop，或明确 reject 并给出 retry 指引，不要把 merge commit 留在本地后失败。
2. pre-push hook 区分真 force 与 behind 非快进，后者提示 `git fetch && git merge --ff-only origin/develop` 后重试。
3. develop-push blocked note 记录刷新后的 ahead/behind，而不是过期 tracking ref 快照。

> **Freely 治理**：这是 raw issue `raw-20261211T014924Z`。实现前请用 `wt-create --raw-key 20261211T014924Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
