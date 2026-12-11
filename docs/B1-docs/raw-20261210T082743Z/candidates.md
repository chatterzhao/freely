# Candidates

## C-20261210T082743Z-A: 依赖清单纳入打包产物
- candidate_format_version: v2
- title: 安装态 freely 具备可读的依赖清单
- status: promoted
- decision_reason: check_python_deps 读 ROOT/requirements.txt，但打包清单未含该文件，安装态 declared=[]
- next_action: 把 requirements.txt 加入 package-allowlist.txt + RED 测试
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - package-allowlist.txt 含 requirements.txt
  - bin/freely-package 产物包含 requirements.txt
  - uvicorn 论断按 raw-20261208T152209Z 实测撤回
- promotion_gate: B1 判定继续，无覆盖者
- open_questions: []
- design_verdict: 实现未完成（清单缺条目）
- anchor_refs:
  - docs/system/workspace/package-allowlist.txt
  - docs/system/workspace/scripts/commands/check_python_deps.py:10
  - docs/B1-docs/raw-20261208T152209Z/issue.md
- promoted_issue_id: I-20261210T082743Z-A
- promoted_issue_path: docs/B2-docs/worktree/package-allowlist/raw-20261210T082743Z/issues/I-20261210T082743Z-A.md
- milestone: M-20261210T082743Z-A
- session_refs: []
