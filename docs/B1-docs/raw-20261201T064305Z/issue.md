---
schema_version: '1'
local_id: raw-20261201T064305Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T064305Z-A
platform_ids:
  github:
    issue_id: '4791'
    url: https://github.com/chatterzhao/freely/issues/4791
    synced_at: ''
  gitee:
    issue_id: IKZAW2
    url: https://gitee.com/zhaoquan/freely/issues/IKZAW2
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/raw-reconciliation-projection-rows/raw-20261201T064305Z/issues/I-20261201T064305Z-A.md
last_synced_comment_at:
  github: '2026-12-07T03:38:42Z'
  gitee: '2026-12-07T03:38:42Z'
hash: ''
created_at: '2026-12-01T06:43:06Z'
updated_at: '2026-12-07T03:38:48Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T064305Z-A
source_candidate: ''
completed_at: '2026-12-07T03:38:41Z'
closeout_note: ''
severity: P1
---

# fix: raw 对账严格比较 phase_state/canonical 表行，平台重建 body 后永久假漂移

workflow_kind: fix

## fix: raw 对账严格比较 phase_state/canonical 表行，平台重建 body 后永久假漂移

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T064305Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T06:43:06Z |
| updated | 2026-12-01T06:43:06Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T064305Z`。实现前请用 `wt-create --raw-key 20261201T064305Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

raw-20261201T042749Z（wt-close MSYS 路径修复）phase_state=absorbed 后，pr-create-guarded Step 0b 的 raw replica reconciliation 反复 block：

```
[raw-reconciliation] gitee: content_diverged — canonical title/body/state/labels/comments differ
[raw-reconciliation] local: content_diverged — local canonical content differs from platforms
```

receipt 显示：
- github body: `| phase_state | absorbed |`、`| canonical | docs/B2-docs/.../I-...-A.md |`
- gitee body: `| phase_state | proposed |`、`| canonical | none |`
- local body: 同 gitee（创建时生成的表）

## 根因

1. platform body 的元数据表由 `sync/issue_create_contract.py: platform_body()` 从 frontmatter 实时渲染（phase_state/canonical/updated 等行）。
2. 本地 issue.md 的资源表只在创建时生成一次；promotion 只改 frontmatter（`raw_metadata_contract`），不重写本地表格。
3. 任何一次平台 body 重建（如 GitHub replica 缺失后 `issue-sync create` 回填、`issue-sync update`）都会让该平台 body 的 phase_state/canonical 行变成当前值，而其他平台 replica 与本地 doc 仍是创建时的 `proposed/none`。
4. `lifecycle/raw_reconciliation.py` 只把 `updated` 行当作投影用占位符比较（_UPDATED_ROW），但注释明确 "Every other table row — including phase_state and created — stays strict"，于是同一类假漂移在 phase_state/canonical 行上必然复现，absorbed 后的 raw 只要平台 body 被重建过就永远无法通过 pr-create。

本次临时处置：手工把本地 issue.md 表行刷新为 absorbed/canonical，再 `issue-sync update` 双平台重建 body，gate 通过（commit f771d8a83）。但这是人肉绕过，根因未修。

## 修复建议

- 与 `updated` 行一致：把 phase_state/canonical 行也视为 frontmatter 投影（要求行存在、值用占位符比较），或
- promotion/phase 变更时统一重写本地文档表格（与 platform_body 同源），并在 `issue-sync update` 后保持本地/平台一致。
- 补回归测试：扩展 docs/system/workspace/scripts/tests/test-updated-row-reconciliation.py，覆盖"平台 body 已重建（absorbed）而本地表仍为 proposed"的场景，断言 gate 不误报 content_diverged，同时保留真正的 phase 分歧检出。

### comment-platform-1
- source: platform
- event: mirrored

## 补充证据（2026-12-05，raw-20261205T094556Z 收口中复现）

执行 `freely issue-sync promote` + `promote-finalize` 后，本地 raw frontmatter 已变为 `phase_state: absorbed`、`absorbed_into: I-...`、`platform_state: closed`，但正文的投影表仍写着 `phase_state: proposed` / `canonical: none` / 旧 `updated`。`meta scaffold check --raw-key ...` 报 3 条 drift；`issue-sync update` 只同步平台正文，不回填本地表格，仍需人工改三行才能通过。

这说明「元数据脚本化」125255Z 覆盖了初始骨架，但**生命周期状态机写 frontmatter 后没有同步正文投影表**；与本 raw 的「平台重建 body 后永久假漂移」同属派生数据漂移，建议把 `promote`/`promote-finalize`/`absorbed` 写入路径统一走一个 body 投影更新器，而不是让每个 AI 手改表格。

#### resolution-20261207T034500Z
- status: adopted
- reason: 补充证据确认同一根因（frontmatter 写入后正文投影表未同步）；本 raw 以对账归一化（Option A）根治假漂移，正文投影更新器（Option B）作为 revisit_trigger 留后续
- resolved_by: chatterzhao


### comment-20261207T033842Z
- source: system
- event: promote_finalized
- children: ["I-20261201T064305Z-A"]

拆解为以下任务:
1. [I-20261201T064305Z-A](will-be-updated)
