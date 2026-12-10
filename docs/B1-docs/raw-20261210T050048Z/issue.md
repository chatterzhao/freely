---
schema_version: '1'
local_id: raw-20261210T050048Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T050048Z-A
platform_ids:
  github:
    issue_id: '5248'
    url: https://github.com/chatterzhao/freely/issues/5248
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T05:00:49Z'
updated_at: '2026-12-10T13:59:08Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261210T050048Z-A
source_candidate: docs/B1-docs/raw-20261210T050048Z/candidates.md#C-20261210T050048Z-A
completed_at: '2026-12-10T13:45:00Z'
closeout_note: ''
severity: P1
---

# fix: milestone 收口无自动回写且 governance-check 未接入门禁

## 现象

已合并并关闭的 I-* issue，其 milestone 仍停留在 `status: active` + `committed_issues`，缺少 `completed_at` / `completed_issues` 回写。

实例：`M-20261209T080840Z-A`
- 合并提交 `701748078` 带 `Freely-Merge-Path: pr-merge-guarded`，走的是本地门禁合并
- I-* `docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/issues/I-20261209T080840Z-A.md` 已 `phase_state: completed`、`platform_state: closed`，GitHub #5237 / Gitee IL1PQA 均 closed
- `docs/milestones.md` 中该 milestone 仍是 `status: active`，条目用 `phase_state: completed`（非惯例的 `status: completed` + `completed_at`），且没有 `completed_issues` 队列

## 证据

1. 全仓没有任何脚本会写 `completed_issues`：`grep -rn completed_issues docs/system/workspace/scripts bin --include=*.py --include=*.sh` 只命中 governance-check 的读校验，没有写入方。
2. `pr-merge-guarded` / `wt-close` / `governance-merge-gate` 均不读写 `docs/milestones.md`；`pr-merge-guarded` 只提示下一步跑 wt-close。
3. 唯一 detector `freely governance-check` 未接入任何 hook / CI / merge gate：
   - `.githooks/pre-push`、`pre-merge-commit` 只调 `governance-merge-gate` / `governance-promotion-gate`
   - `.github/workflows/pr-merge-guard.yml` 只创建 check-run，由 `pr-merge-guarded` 置 success
   - `governance-check` 只在 `freely governance-check` 子命令里被调用
4. 该 detector 在 develop 上已输出 307 行 FAIL（含本条实例），因为从不参与门禁，无人处理。
5. `governance-merge-gate` 对「phase completed 但不在 completed_issues」只产生 warning，不阻断；反向「active milestone 仍挂着 completed issue」也没人管。

## 补充：completed 队列本身没有单一模型

`docs/milestones.md` 当前三种写法并存：
- committed_issues + completed_issues 都列（133 个，最近惯例：committed 条目写 `status: completed` + `completed_at`，再在 completed_issues 列一次）
- 只列 completed_issues（40 个）
- 只列 committed_issues（128 个，多为 active）

而 `governance-check` 的 `check_milestone_issue_phase_queue_alignment` 要求 issue 按其 I-* 文档 `phase_state` **只出现在一个队列**，于是「committed 条目 + completed_issues 并存」的 133 个全部被判 FAIL。规则与惯例直接冲突，detector 即使接入门禁也会全量红。

同函数只认正文里的 `- phase_state:` 行；只有 frontmatter `phase_state:` 的 I-* 会被误报 missing phase_state（example: I-20261209T080840Z-A）。

## 根因

milestone 收口只有 `freely-milestone-planning-state-maintenance` skill 的口头叙事（verification/cleanup 完成后回写 completed queue），既无执行脚本也无门禁兜底。谁收口依赖主管是否记得，且发生在 PR 合并之后、收口者不在同一工位，天然容易漏。

## 影响

- `docs/milestones.md` 与 committed/completed 真实状态长期漂移，主管调度基于错误队列
- 门禁无法区分「真没做完」和「做完了但没回写」
- 每次靠人工发现和手工修，且修复本身要走新工位

## 修复方向（待 B1 收敛）

1. 先定义唯一 milestone 队列模型（推荐：completed 项同时保留 committed 条目并写 `status: completed` + `completed_at`，completed_issues 作为完成索引；或彻底只保留 completed_issues）。模型变了要同步 governance-check 规则。
2. 提供确定性收口命令（如 `freely milestone-close <issue-id>`）：校验 I-* `phase_state=completed` + 平台 closed + 合并已进 develop 后，原子地写 `status`/`completed_at`/`completed_issues`。
3. 或把回写接进 `freely wt-close` 终态（它已知道 raw key、I-* 路径与平台状态）。
4. 把 milestone 队列对齐检查接入至少一个强制门禁（pre-push 或 pr-merge），并对历史 FAIL 分批清零或显式白名单。
5. 修 `check_milestone_issue_phase_queue_alignment` 的 phase_state 读取：兼容 frontmatter。

## 验收

- 新合并并关闭的 I-*，收口后对应 milestone 自动进入正确队列且 `status`/`completed_at` 正确
- 故意制造漂移时，至少一个强制门禁能阻断
- 本次实例 `M-20261209T080840Z-A` 被正确收口

> **Freely 治理**：这是 raw issue `raw-20261210T050048Z`。实现前请用 `wt-create --raw-key 20261210T050048Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
