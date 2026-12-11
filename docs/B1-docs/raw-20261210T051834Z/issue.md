---
schema_version: '1'
local_id: raw-20261210T051834Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T051834Z-A
platform_ids:
  gitee:
    issue_id: IL1TYE
    url: https://gitee.com/zhaoquan/freely/issues/IL1TYE
    synced_at: ''
  github:
    issue_id: '5252'
    url: https://github.com/chatterzhao/freely/issues/5252
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T05:18:35Z'
updated_at: '2026-12-11T17:42:53+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T09:50:00Z'
closeout_note: ''
severity: P1
---

# fix: 全量校准 milestones.md 中与真实状态不符的 milestone/issue 状态

## 现象

`docs/milestones.md` 中大量 milestone / I-* 条目的状态与真实情况不符，不止 `M-20261209T080840Z-A` 一个。

实例：
- `M-20261209T080840Z-A`：I-* 已 `phase_state: completed`、平台已 closed、已合并进 develop，条目仍写 `phase_state: completed`（惯例 key 应为 `status`），缺 `completed_at`，也没有 `completed_issues` 索引。
- 用「committed 条目标了 completed 但缺 `completed_at`，或没进 `completed_issues`」做只读扫描，命中 **243 个 milestone 块**，例如：
  - `M-20261208T112238Z-A` / `I-20261208T112238Z-A`（completed 未进 completed_issues）
  - `M-20261207T070858Z-A` / `I-20261207T070858Z-A`
  - `M-20261205T094556Z-A`（completed 缺 completed_at）
  - `M-20261201T093053Z-A`（completed 缺 completed_at）
- 同时存在三种队列写法：133 个 committed+completed 双列，40 个仅 completed，128 个仅 committed。

## 为什么不是同一条 raw

机制缺失（无自动回写、detector 未接门禁、队列模型冲突）由 `raw-20261210T050048Z` 负责。本条只负责**存量数据校准**：把已经发生的历史漂移按真实状态修正，并产出可审计报告。

## 校准方法（按 key 核对本地 + 平台）

对每个 milestone 的 `{key}`（M-{key}-A / C-{key}-* / I-{key}-* / raw-{key}）：

1. 本地事实：
   - raw：`docs/B1-docs/raw-{key}/issue.md`（phase_state / platform_state / absorbed_into / completed_at）
   - I-*：`docs/B2-docs/**/raw-{key}/issues/I-{key}-*.md`（phase_state / platform_state / platform_ids）
   - 实现是否真进 develop：`git log --all --grep={key}`、`git log develop -- <issue_path>`、关键产物路径是否存在
   - progress / verification / code-review 证据是否存在
2. 平台事实（按标题 `[RAW-{key}]` / `[I-{key}]` 精确搜索，不用模糊匹配）：
   - GitHub：`gh issue list/view`，取 state、closedAt、labels
   - Gitee：`issues?state=all` + 标题 key 匹配，取 state、finished_at、labels
3. 推导优先级：
   - 已合并进 develop + I-* `phase_state=completed` + 平台 closed → milestone 条目 `status: completed` + 真实 `completed_at`（取平台 closedAt/finished_at，缺失时用合并提交时间）+ 进 `completed_issues`
   - 未合并 / 平台 open → 保持 active/committed，不得提前标 completed
   - 已 dropped / superseded → 进 dropped 或按现行模型显式标注
4. 冲突时以平台 closed 状态 + develop 落地证据为准；仅有本地态或仅有平台态都要在报告中标注为不确定，不硬改。

## 影响

- 主管基于错误队列调度：已完成项被当成在办，未完成项被当成完成
- `governance-check` 已有 307 条对齐 FAIL，人工无法分辨哪些是真问题
- 每次收口靠猜，进一步放大漂移

## 修复方案（待 B1 收敛）

- 一次性校准脚本：支持 `--dry-run` / `--apply` / `--key <key>` / 全量
- 严格按 key 查询本地与平台，输出每个 key 的判决依据（平台 state、closed_at、合并提交、证据路径）
- 按 `raw-20261210T050048Z` 收敛出的唯一队列模型重写 `status` / `completed_at` / `completed_issues` / `phase_state`
- 幂等：重复执行不产生二次改动；dry-run 与 apply 差异必须可解释
- 产物：校准报告 + 变更清单 + 未决/不确定清单

## 验收

- 全量扫描后，`docs/milestones.md` 中不存在「状态与真实情况冲突」的条目，或每条冲突都有显式理由
- `M-20261209T080840Z-A` 等已知实例被修正
- 报告中能证明每个 key 都查过本地与平台，引用了平台 state/closed_at 与 develop 合并证据
- 校准脚本可重复执行且幂等
- 不修改任何未合并/仍在办条目的真实状态

> **Freely 治理**：这是 raw issue `raw-20261210T051834Z`。实现前请用 `wt-create --raw-key 20261210T051834Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
