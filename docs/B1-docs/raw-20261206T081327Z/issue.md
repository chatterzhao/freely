---
schema_version: '1'
local_id: raw-20261206T081327Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261206T081327Z-A
platform_ids:
  github:
    issue_id: '4864'
    url: https://github.com/chatterzhao/freely/issues/4864
    synced_at: ''
  gitee:
    issue_id: IL0S92
    url: https://gitee.com/zhaoquan/freely/issues/IL0S92
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/issues/I-20261206T081327Z-A.md
last_synced_comment_at:
  github: '2026-12-06T10:57:53Z'
  gitee: '2026-12-06T10:57:53Z'
hash: ''
created_at: '2026-12-06T08:13:27Z'
updated_at: '2026-12-06T10:57:58Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261206T081327Z-A
source_candidate: ''
completed_at: '2026-12-06T10:57:52Z'
closeout_note: ''
severity: P1
---

# fix: feedback edit 无本地 raw 文档时平台发现 ids 回归

workflow_kind: fix

## fix: feedback edit 无本地 raw 文档时平台发现 ids 回归

| Field | Value |
|-------|-------|
| local_id | `raw-20261206T081327Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-06T08:13:27Z |
| updated | 2026-12-06T08:13:27Z |

---

> **Freely 治理**：这是 raw issue `raw-20261206T081327Z`。实现前请用 `wt-create --raw-key 20261206T081327Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
2026-12-06 对刚创建的 raw-20261206T080153Z 执行 freely feedback edit --raw-key 20261206T080153Z --title ... --body ...，本地 docs/B1-docs/raw-20261206T080153Z/issue.md 尚未物化（feedback create 本就不生成本地文档）。命令报 platform adapter rc=1，GitHub / Gitee 均 no issue_id for github/gitee，并出现内联 python SyntaxError：
- json.dumps(p:issue_id:str(i.get(issue_number for p) if any(i.get(issue_number) for i in d.values()) else {})
- json.dumps(p:)
- i.get(issue_number) for i in d.items()

## 根因
raw-20261125T100958Z 已实现并合并「feedback edit 缺本地文档时按 raw key 从平台发现 ids」，但当前 develop 上该路径再次失败。错误形态显示平台发现回执到 issue_id 提取的内联 python 构造存在语法/取值回归，导致双平台都拿不到 issue_id；不是凭证问题（同一会话 freely feedback create / freely comment 都成功）。

## 影响
feedback create 后无法直接 edit；用户只能改用 freely comment 追加内容，body/title 无法更新。该命令链断裂会反复迫使 agent 找绕过方式，违反吃狗粮原则。原 raw-20261125T100958Z 已 closed，封装 comment 拒绝追加回归证据，需要新 raw 承接。

## 修复方案
在 cmd_feedback edit 的平台发现路径恢复 raw-20261125T100958Z 的契约：无本地 issue.md 时，按 raw key 通过 platform-adapter 只读发现双平台 issue_id，再 update_issue；禁止要求 wt-create 先行，因为 wt-create 有很多前提条件，特别是确定要认领做这个issue 才执行，但是更新或者编辑 issue 不一定就是要认领并推进这个issue。用独立且可测的 python 模块/函数替代内联 python 字符串拼接，避免引号与生成器表达式破损；双平台部分失败必须逐平台汇总 rc。

## 验收
1) 在只存在平台单、无本地 docs/B1-docs/raw-<key>/issue.md 的情况下，feedback edit --raw-key <key> --title 与 --body 均 rc=0，且双平台标题/正文实际更新；2) 平台不可读或部分失败时输出逐平台可操作回执，非零退出；3) 回归测试覆盖 create -> edit 无本地文档链路，并固定 issue_id 发现失败不得误报成功；4) 不要求 wt-create，不写本地 issue.md，不改变 comment 语义。

### comment-20261206T105753Z
- source: system
- event: promote_finalized
- children: ["I-20261206T081327Z-A"]

拆解为以下任务:
1. [I-20261206T081327Z-A](will-be-updated)
