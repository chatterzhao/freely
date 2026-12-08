---
schema_version: '1'
local_id: raw-20261104T080152Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261104T080152Z-A
platform_ids:
  gitee:
    issue_id: IKSWC2
    url: https://gitee.com/zhaoquan/freely/issues/IKSWC2
    synced_at: ''
  github:
    issue_id: '4174'
    url: https://github.com/chatterzhao/freely/issues/4174
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261104T080152Z/issues/I-20261104T080152Z-A.md
last_synced_comment_at:
  github: '2026-12-08T04:44:50Z'
  gitee: '2026-12-08T04:44:50Z'
hash: ''
created_at: '2026-11-04T08:01:52Z'
updated_at: '2026-12-08T04:44:56Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261104T080152Z-A
source_candidate: ''
completed_at: '2026-12-08T04:45:00Z'
closeout_note: ''
---

# fix: 生成的 AGENTS 仍注入已废弃的 skill 名与参数

## 根因
`ensure_project_agents_md` 生成的 AGENTS 文本仍使用旧语义：已不存在的 skill 名、旧 `--skill` 参数、把 `test-pre-merge-*` 写进 merge 链。新项目从第一天就被注入错误用法。

## 证据
- `runtime/freely:8630-8690` 的 `ensure_project_agents_md` 模板仍写 `freely-fix-execution` / `freely-feature-execution`。
- 当前 skills 目录已无这两个 skill，实际入口是 `freely-workflow-guarded-execution` 等。
- 模板仍使用 `--skill` 旧参数。
- 模板把 `test-pre-merge-*` 写进 merge 链，与 LAWS 的「不作为 merge source」冲突。
- `tools.md` 仍以 iflow/codex/kiro-cli 为主，而现网已是 ACP + agent-table。

## 影响
- 新项目生成的 AGENTS.md 直接教错流程。
- agent 按生成文本执行会被门禁打回，首跳失败。
- 与治理文档的当前状态不一致，形成第二真源。

## 修复方案
1. 生成模板改为引用当前 skill 名与参数，删除 `--skill` 旧用法。
2. merge 链只写 `pr-create-guarded → pr-review-guarded → pr-merge-guarded`，明确 `test-pre-merge-*` 只提供测试证据。
3. `tools.md` 更新为 ACP + agent-table 的当前形态。
4. 加生成物一致性测试：生成文本中的 skill 名/参数必须存在于当前仓库。

## 验收标准
- RED：对任意新项目执行 init，生成的 AGENTS 中不得出现 `freely-fix-execution` / `freely-feature-execution` / `--skill`。
- GREEN：生成文本里的每个 skill 名都能在 `docs/system/workspace/skills/` 找到。
- GREEN：merge 链与 LAWS 第 2 章一致，无 `test-pre-merge-*` 作为 merge source。
- GREEN：`tools.md` 与实际 ACP/agent-table 一致。

### comment-20261208T044449Z
- source: system
- event: promote_finalized
- children: ["I-20261104T080152Z-A"]

拆解为以下任务:
1. [I-20261104T080152Z-A](will-be-updated)
