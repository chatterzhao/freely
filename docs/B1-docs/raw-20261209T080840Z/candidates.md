---
candidate_id: C-20261209T080840Z-A
status: promoted
source_raw: raw-20261209T080840Z
created_at: 2026-12-09
milestone: M-20261209T080840Z-A
---
# Candidates

## C-20261209T080840Z-A: freely init 发现 overlay 工具
- candidate_format_version: v2
- title: 修复 init 工具发现调用方式，走 query --list 含 overlay
- status: promoted
- design_verdict: bug
- anchor_refs:
  - tool-registry-query.py:7「--list (list all tool names)」
  - _resolve_registry 4 层 overlay precedence
  - freely:21479 错误调用 _list_tools
- decision_reason: 调用不存在的子命令，兜底 grep 不读 overlay；改 --list 即可复用 query 的 overlay 合并。
- next_action: B2 → RED → dev → GREEN → PR → merge → wt-close
- revisit_trigger: 若 init 已用 --list 且 overlay 工具可发现
- non_goals: 不改 query 脚本；不改 overlay 机制；不改 PR2 范围
- acceptance_criteria:
  - AC-1: init 用 query --list 列举工具
  - AC-2: overlay 声明的自定义工具可被发现
  - AC-3: 现有 4 工具发现不变
  - AC-4: 补 RED-GREEN 测试覆盖调用方式
- promotion_gate: B2 齐备 + RED 先于实现 + GREEN 全绿
- open_questions: []
- acceptance_reviews:
  - reviewer: self
  - mode: self-review
  - verdict: pass
  - summary: B0 广搜确认 --list 是唯一正确列举入口且含 overlay；Option B/C 排除
- promoted_issue_id: I-20261209T080840Z-A
- promoted_issue_path: docs/B2-docs/config/acp-tool-config/raw-20261209T080840Z/issues/I-20261209T080840Z-A.md
- milestone: M-20261209T080840Z-A
- session_refs: []
