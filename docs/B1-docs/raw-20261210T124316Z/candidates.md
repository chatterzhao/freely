---
candidate_id: C-20261210T124316Z-A
status: promoted
source_raw: raw-20261210T124316Z
created_at: 2026-12-10
milestone: M-20261210T124316Z-A
---

## C-20261210T124316Z-A: scan 过滤 prunable 幽灵工位

- candidate_format_version: v2
- title: 扫描器消费 git prunable 信号，不把失效工位注册列为 ready 任务
- status: promoted
- design_verdict: 实现未完成（工位解析层未消费 git 的 prunable 信号）
- anchor_refs:
  - `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:432 list_all_worktrees()` 解析循环无 prunable 分支
  - `task-lifecycle-scan.py:844 wt_by_raw` 把所有 worktree（含幽灵）纳入 all_keys
  - raw-20261210T124316Z 验收：ready 批次不再含 prunable key
  - git porcelain 契约：`prunable <reason>` = 注册目录不存在
- decision_reason: 在工位解析单一入口识别并过滤 prunable（并校验路径存在），让 find_worktree 复用同一结果，消除双解析漂移；scan 保持只读，不自动 prune。
- next_action: B2 物化 I-20261210T124316Z-A + prd/pre-tests/tasks/code-review
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - 含 prunable 注册的项目执行 scan，ready 批次不含这些 key
  - `list_all_worktrees()` 不返回 prunable 或目录不存在的工位
  - `find_worktree()` 不返回幽灵工位路径
  - 正常有效工位仍被正确识别（不回归）
  - RED→dev→GREEN 全绿，cross-platform gate 通过
- promotion_gate: 上述验收可测试并写入 pre-tests；不绕过门禁
- open_questions: []
- acceptance_reviews:
  - reviewer: hwcloud (reviewer_01)
  - mode: subagent
  - summary: 核对 porcelain 解析调用链与本次项目迁移中观察到的幽灵工位现象，确认修复应落在解析层而非索引层，scan 保持只读。
  - verdict: pass
- promoted_issue_id: I-20261210T124316Z-A
- promoted_issue_path: docs/B2-docs/runtime/scan/raw-20261210T124316Z/issues/I-20261210T124316Z-A.md
- milestone: M-20261210T124316Z-A
- session_refs: []
