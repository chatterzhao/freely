---
candidate_id: C-20261206T081327Z-A
status: promoted
source_raw: raw-20261206T081327Z
created_at: 2026-12-06
milestone: M-20261206T081327Z-A
---

# Candidates

## C-20261206T081327Z-A: feedback edit 平台发现独立模块

- candidate_format_version: v2
- title: 用独立可测模块替代 cmd_feedback edit 的内联平台 ID 提取
- status: promoted
- design_verdict: 实现偏差
- anchor_refs:
  - `docs/system/workspace/scripts/runtime/freely:25178-25183` 内联 python 平台发现块
  - `git 35c60d706`「feedback edit 缺本地文档时按 raw key 平台发现（#4704）」
  - `docs/system/workspace/scripts/sync/platform-adapter.py search` 返回双平台 issue_number
  - raw 验收 1-4
- decision_reason: bash 对嵌套双引号内 `{...}` 的花括号展开/分词使内联 Python 在运行时变形；契约正确、实现脆弱且不可单测。
- next_action: 进入 B2，物化 I-20261206T081327Z-A；新增独立模块、替换 edit 分支、补单测与静态/E2E 回归。
- revisit_trigger: 若平台发现回执结构变化或需要新的平台写语义，回 B1 重审；不得借机要求 wt-create。
- acceptance_criteria:
  - 无本地 raw 文档时 `feedback edit --title/--body` 双平台 rc=0 且标题/正文实际更新
  - 平台部分失败/无 issue_id 时逐平台可操作回执且非零退出
  - 回归测试覆盖模块解析与 edit 分支不再含内联 python；发现失败不得误报成功
  - 不要求 wt-create、不写本地 issue.md、不改 comment 语义
- promotion_gate: B1 决策为 Option C，证据含真实 bash -x 复现与平台发现回执结构，且不改门禁。
- open_questions: []
- acceptance_reviews:
  - reviewer: independent-reviewer
  - mode: subagent
  - summary: 复核 bash -x 复现与内联表达式行为，确认根因是实现偏差而非设计错误；Option C 不要求 wt-create、不放宽门禁，验收可执行。
  - verdict: pass
- promoted_issue_id: I-20261206T081327Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/issues/I-20261206T081327Z-A.md
- milestone: M-20261206T081327Z-A
- session_refs:
  - tool: workbuddy
  - session_id: current-session
  - jsonl_path: unavailable://workbuddy-current-session
  - role: owner
