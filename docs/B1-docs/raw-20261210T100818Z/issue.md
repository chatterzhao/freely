---
schema_version: '1'
local_id: raw-20261210T100818Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T100818Z-A
platform_ids:
  github:
    issue_id: '5291'
    url: https://github.com/chatterzhao/freely/issues/5291
    synced_at: ''
  gitee:
    issue_id: IL1Y1E
    url: https://gitee.com/zhaoquan/freely/issues/IL1Y1E
    synced_at: '2026-12-10T11:26:21Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/issues/I-20261210T100818Z-A.md
last_synced_comment_at:
  github: '2026-12-10T11:26:21Z'
  gitee: '2026-12-10T11:26:21Z'
hash: ''
created_at: '2026-12-10T10:08:19Z'
updated_at: '2026-12-11T04:30:41Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T100818Z-A
source_candidate: ''
completed_at: '2026-12-10T11:24:00Z'
closeout_note: ''
severity: P2
---

# fix: feedback edit 无本地文档路径谎报「local issue.md body updated」并泄漏 /tmp 临时文件

<!-- workflow_kind: fix -->

## 复盘说明

本 issue 由一次 dogfood 复核发现。初判时我曾把「`feedback edit` 不依赖本地物化 issue」整体当作缺陷，检索设计记录后确认**那是刻意设计**，已撤回该判断。本 issue 只保留该设计路径上真正未被覆盖的实现残留。

## 设计前提（已确认，非缺陷）

`feedback edit` 在本地 `docs/B1-docs/raw-<key>/issue.md` 缺失时走平台发现路径，**不物化本地 issue.md**，这是三处一致的刻意决定：

- `docs/B1-docs/raw-20261125T100958Z/`（I-20261125T100958Z-A，「feedback edit 与 wt-create 解耦」）验收 4：「不要求 wt-create，不写本地 issue.md，不改变 comment 语义」。
- `docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/prd.md` §非目标：「不要求 wt-create、不写本地 issue.md」。
- 同目录 `code-reviews/implementation-decision-note.md` `boundary_non_goals`：「不改 platform-adapter 契约、不要求 wt-create、**不写本地 issue.md**、不改 comment 语义」。
- 同目录 `code-reviews/pr-review-raw-20261206T081327Z.md` Q1：「discovery 模块只读 `platform-adapter search` JSON 并输出**临时 frontmatter**，不写平台、不物化本地长期文档」。
- 设计依据：`docs/LAWS.md` §2C「所有其他项目上下文必须由 AI 从项目文件中发现」；「modifying a raw issue does not imply implementing it」。

因此「不依赖本地物化 issue」本身正确，**不需要改**。

## 缺陷 1：无本地文档路径谎报本地已更新

`docs/system/workspace/scripts/runtime/freely`：

- `:25304` `_issue_file="$SELF_ROOT/docs/B1-docs/${local_id}/issue.md"`
- `:25306-25311` 该文件不存在时，**把 `_issue_file` 重新赋值为 `mktemp /tmp/freely-feedback-edit-issue.XXXXXX`**，并把 `feedback_edit_discovery.py` 产出的临时 frontmatter 写进去。
- `:25378-25392` `--body` 存在时，把新正文写进 `$_issue_file`。
- `:25393` 无条件打印 `[feedback] local issue.md body updated`。

在无本地文档路径下，`$_issue_file` 是 `/tmp` 里的临时 stub，不是 `docs/B1-docs/raw-<key>/issue.md`。命令却告诉操作者本地 issue.md 已更新——与该 story 自己的非目标「不写本地 issue.md」直接冲突：设计声明不写，命令声明写了。

实测证据：本轮对 32 条 raw 执行 `feedback edit --body`，每条都输出 `[feedback] local issue.md body updated`，但 `docs/B1-docs/` 下未生成任何 `raw-20261210T08*` 目录，`git status` 干净。

## 缺陷 2：成功路径不清理临时文件

`rm -f "$_issue_file"` 在整个 edit 分支中只出现一次，位于 `:25310` 的 discovery 失败分支。成功路径无 `rm`、无 `trap`。

实测证据：`/tmp` 下残留 34 个 `freely-feedback-edit-issue.*`（单次批量 32 条 + 2 次单条验证），内容为 frontmatter stub + 新正文，例如 `local_id: raw-20261210T083301Z` / `platform_ids: github 5288 / gitee IL1WMZ`。

## 缺陷 3：AT-001 的「不写本地 issue.md」验收从未被真正断言

`docs/B2-docs/human/feedback/raw-20261125T100958Z/verification/pre-tests.md` 的 Unit test_tasks 第 4 条写明「缺本地文件时不写本地 issue.md」，但 `docs/system/workspace/scripts/tests/test-feedback-edit-platform-discovery.py` 中没有对应断言：

- 该文件只做两类检查：对 `runtime/freely` edit 分支的**源码字符串结构断言**（`:53-64`），以及一个**测试内部自建的 `discover()` 玩具模型**（`:67-79`）——该函数不驱动任何真实代码路径。
- 因此「不写本地 issue.md」既没被验证，缺陷 1 的谎报也没被拦住。

## 修复方向（不在本 issue 内实施）

1. 用一个显式标志区分「真实本地 issue.md」与「临时 stub」；仅在前者时写回并打印 `local issue.md body updated`，后者改为不写、并打印如 `no local issue.md — platform-only update`。
2. 成功路径 `rm -f` 临时文件，或用 `trap` 兜底。
3. 给 AT-001 补上第 4 条的真实断言（无本地文档时 `docs/B1-docs/raw-<key>/` 不被创建），并补一条断言覆盖临时文件清理。

## 修复时的硬约束

`bin/check-runtime-size` 在 HEAD 已是 RED：`freely` 27309 行 > 预算 27166（`docs/system/workspace/scripts/runtime/.size-budget`），超 143 行。门禁提示为「extract a subcommand into bin/<cmd>; do not raise the budget」。本修复需净减行或外抽，不能靠抬高预算通过。

## 复现

```
cd <任意无 docs/B1-docs/raw-<key>/ 的 freely 仓库>
freely feedback create --title "..." --body "..." --kind fix
freely feedback edit --raw-key <key> --body "..."
# 观察：输出 [feedback] local issue.md body updated
ls docs/B1-docs/raw-<key>/   # 不存在
ls /tmp/freely-feedback-edit-issue.*   # 残留
```

> **Freely 治理**：这是 raw issue `raw-20261210T100818Z`。实现前请用 `wt-create --raw-key 20261210T100818Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261210T112616Z
- source: system
- event: promote_finalized
- children: ["I-20261210T100818Z-A"]

拆解为以下任务:
1. [I-20261210T100818Z-A](will-be-updated)
