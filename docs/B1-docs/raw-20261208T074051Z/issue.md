---
schema_version: '1'
local_id: raw-20261208T074051Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T074051Z-A
platform_ids:
  gitee:
    issue_id: IL1BLF
    url: https://gitee.com/zhaoquan/freely/issues/IL1BLF
    synced_at: ''
  github:
    issue_id: '5014'
    url: https://github.com/chatterzhao/freely/issues/5014
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/raw-closeout-b1-gate/raw-20261208T074051Z/issues/I-20261208T074051Z-A.md
last_synced_comment_at:
  github: '2026-12-08T08:26:23Z'
  gitee: '2026-12-08T08:26:23Z'
hash: ''
created_at: '2026-12-08T07:40:51Z'
updated_at: '2026-12-08T09:23:55Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T074051Z-A
source_candidate: docs/B1-docs/raw-20261208T074051Z/candidates.md#C-20261208T074051Z-A
completed_at: '2026-12-08T08:30:00Z'
closeout_note: ''
severity: P1
---

# fix: raw 关闭缺少本地 B1 终态门禁，平台旁路可绕过治理留痕

## 背景 / 问题

freely 的既有设计是：**关闭任何 issue 只有两种合法理由——推进完成（completed/absorbed），或经 B1 研究后判定 dropped**。但当前只有 `issue-sync close → close-platforms` 这条路径有本地相位门禁；平台适配器层存在多条可绕过路径：

- `platform-adapter.py:1391 close_dropped()`：直接评论 + 关闭双平台，零本地校验。本次 `raw-20261208T060346Z`（GH #5006 / Gitee IL19W7）就是通过它关闭的：双平台有指向 `raw-20261208T061941Z`（#5007）的评论，但仓库内全仓 grep / git log 均无任何痕迹。
- `close_issue_by_raw_key()`、通用 `close-multi` / `close-local-id` 同理。
- `wt-close:1148-1198` 的 `--force` 分支先 `transition_issue(..., dropped)` 再 `close-dropped`，且不要求 `brainstorms.md` / `candidates.md` 存在；工作树随后被删除，代码注释把“平台评论”称为 durable audit trail，但平台评论不随仓库持久化。

结果：后续人或 AI 无法在仓库内重建“为什么这样关”，可能重复立项、无理由重启，或无法评审当时的证据是否已被推翻。

## 期望（实现）

1. 新增只读闸门 `assert_legal_raw_close(raw_key, root, require_committed=True)`（放 `lifecycle/raw_lifecycle_effects.py` 或独立 `raw_closeout_gate.py`），失败即 `unknown` / fail-closed，不产生任何平台写入。
2. 闸门检查内容：
   - `docs/B1-docs/raw-<key>/issue.md` 存在，`schema_version=1`，`phase_state ∈ {absorbed, dropped}`，通过 `raw_metadata_contract` 校验（`dropped` 需 `completed_at` + `closeout_note`；`absorbed` 需 I-* owner 或 canonical path）。
   - `brainstorms.md` 存在，`## 0. 设计意图审计` 有二元决策行与证据：后继 issue/raw 的 URL 与原文引用，或证伪项逐条结论。合并/重复场景把关键细节逐字搬到存活 issue 并标 `(was #N)`。`absorbed` 额外要求 `candidates.md`。
   - 产物必须是**已提交**状态，且满足二选一：**当前分支已提交且存在指向 develop 的 open PR（PR 包含这些 commit）**，或**产物已在 develop**。只在工作树存在不算；PR 必须目标为 develop 且分支包含产物；PR/git 读取失败按 unknown。
   - 注意：标准流程里平台关单发生在 merge 之前（`pr-merge-guarded` → `merge_issue_sync.py:44-51` → `issue-sync batch` → `cmd-batch.sh:103-112` → `cmd_close` → `close-platforms` → auto-commit → merge），因此**不能**只要求 develop 已包含产物，否则会阻断合法关单。
3. 接入点（缺一即仍可旁路）：
   - `platform-adapter.py::close_dropped()` 开头（最关键，堵住本次旁路）；
   - `platform-adapter.py::close_issue_by_raw_key()`；
   - `raw_lifecycle_effects.py::close_platforms()`，把现有元数据门禁升级为 B1 + PR/develop 门禁；
   - `bin/issue-sync.d/cmd-promote-finalize.sh`，在写本地状态前；
   - `docs/system/workspace/scripts/worktree/wt-close` 的 `--force` dropped 分支，在 `transition_issue` 之前。
   - `close-orphans` 是副本修复通道，如需保留必须显式 `require_b1=False` 并写明理由，不得默默豁免。
4. 门禁 stderr 必须包含**拒绝理由 + 收益 + 可执行修复路径 + skill 指针**。采用以下文案：

```text
[关闭拒绝] 检测到正在请求关闭平台 issue <id>，但本地尚未完成该 issue 的合法处置，拒绝写入平台。

freely 只允许两种关单理由：① 推进完成（completed/absorbed）；② 经 B1 研究后判定 dropped。
两者都必须先在本地建工位并走完 B1——dropped 也不例外。B1 会把「当时如何处置、依据是什么、
后续如何引用」固化成仓库内可评审的记录。

为什么 dropped 也不能跳过：没有这份记录，后来者（人或 AI）无法判断当时的证据是否已被推翻，
还是仅仅因为不知道历史而重开同一议题，也无法评审是否需要重新定性。跳过 B1 省下的是当下几分钟，
代价是未来的重复立项或错误决策。

修复路径：
1. 若本地尚无工位：
   freely wt-create --raw-key <key> --source platform --kind <fix|feature|hotfix> --slug <slug>
   （--kind/--slug 必填；若该 raw 已是终态，需显式加 --reopen，不得悄悄重开）
2. 完成 B1 §0：skill:freely-doc-B1_IBM-execution
   docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md
3. 提交结果并创建指向 develop 的 PR（或先合并），再执行关闭。
   absorbed 路径在 promote 完成后使用：
   freely issue-sync promote-finalize <key>
```

5. 在 B1 skill 与门禁说明中加入一句收益引导：**「B1 终态记录是关单的可复现理由：它让后续人和 AI 在没有平台凭证时也能重建「为什么这样关」，避免重复立项或无理由重启；缺少它时任何平台关闭都不合法。」**

## 边界 / 不做

- 不回填 `raw-20261208T060346Z`（GH #5006）的本地记录，用户已明确不需要；本 raw 只修门禁。
- 不改 `raw_metadata_contract` 的既有约束：`absorbed_into` 只接受 `I-*`；`dropped` 不得带 `absorbed_into` / `canonical_issue_path`。raw→raw 归并的后继只能写在 `closeout_note` + B1 brainstorms.md。
- 不改平台 close reason 映射（absorbed → completed，dropped → not planned）。
- 不把检查做成「补空文本即可绕过」的字段门禁；读取失败必须 fail-closed。
- 不替代 `close-orphans` 的副本修复职责，但要显式豁免且留理由。

## 验收

- 直接调用 `platform-adapter.py close-dropped <raw>` 且本地无 B1 产物 → 非零退出，**零平台写入**。
- `wt-close --force` 对无 B1 产物的 raw → 在 `transition_issue` 之前拒绝，本地状态不被改脏。
- 标准 B1 dropped 流程：产物已提交 + 指向 develop 的 open PR → `issue-sync batch` / `cmd_close` 在 merge 前成功关单。
- 产物已合并进 develop → 关单成功。
- PR 查询失败、git 读取失败、平台不可读 → 显式 unknown / 拒绝，不被当作“无记录即合法”。
- stderr 逐字包含上述修复命令、`skill:freely-doc-B1_IBM-execution` 与 SKILL.md 路径。

## 关联

- 触发案例：`raw-20261208T060346Z`（GH #5006 / Gitee IL19W7）平台已关闭、本地无记录，本次不回填。
- 相邻能力：`raw-20261205T063823Z`（外部 issue 收养）、`raw-20261205T062047Z`（B1 §0 dropped 引导）、`raw-20261125T071429Z`（平台副本 truth 门禁）。

> **Freely 治理**：这是 raw issue `raw-20261208T074051Z`。实现前请用 `wt-create --raw-key 20261208T074051Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T082623Z
- source: system
- event: promote_finalized
- children: ["I-20261208T074051Z-A"]

拆解为以下任务:
1. [I-20261208T074051Z-A](will-be-updated)
