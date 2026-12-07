---
candidate_id: C-20261130T135652Z-A
status: promoted
source_raw: raw-20261130T135652Z
created_at: 2026-12-07
milestone: M-20261130T135652Z-A
---

## C-20261130T135652Z-A: checkpoint-guard 回归测试修复与 bad substitution 锁定

- candidate_format_version: v2
- title: 修复 checkpoint-guard 回归测试并把空数组崩溃钉进 test-all
- status: promoted
- design_verdict: 实现未完成
- anchor_refs:
  - docs/system/workspace/scripts/quality/checkpoint-guard:165-170
  - docs/system/workspace/scripts/tests/test-checkpoint-guard:26-34
  - docs/LAWS.md:76,78
  - commit b678b8204（FAIL_ON_REQUIRED 默认改为 1）
  - commit 08aa12057（修掉 ${#arr[@]:-0}）
- decision_reason: 生产修复已落地，但唯一回归测试因 fail-closed 默认变更而永久 RED，且未进入 test-all；不改门禁语义，只修测试消费退出码的方式并接入常规验证。
- next_action: B2 物化 I-20261130T135652Z-A，写 pre-tests（RED 为当前 test-checkpoint-guard 在 mixed 处提前退出），dev 修测试与 test-all 列表，test 工位验证 GREEN，走 guarded PR。
- revisit_trigger: 若 checkpoint-guard 的默认退出码语义再次变化，重新校准本测试。
- acceptance_criteria:
  - clean 场景：checkpoint-guard rc=0，输出 checkpoint_required: no，且不含 bad substitution
  - mixed 场景：rc=2，输出 checkpoint_required: yes 与 mixed_control_and_product_planes，且不含 bad substitution
  - staged-only mixed 场景：rc=2
  - bin/test-all CORE 包含 test-checkpoint-guard，常规验证会执行该回归
- promotion_gate: 测试文件修复完成且 test-checkpoint-guard 全绿；test-all CORE 已接入；不改变 checkpoint-guard 的 fail-closed 默认值。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-review
  - mode: inline
  - summary: 生产代码已是 issue 要求的写法；缺口在测试未捕获 rc=2 且未进入 test-all，方案不改门禁语义。
  - verdict: pass
- promoted_issue_id: I-20261130T135652Z-A
- promoted_issue_path: docs/B2-docs/gate/checkpoint-commit-and-multi-worktree-supervision-governance/raw-20261130T135652Z/issues/I-20261130T135652Z-A.md
- milestone: M-20261130T135652Z-A
- session_refs:
  - tool: dsh
    session_id: current
    jsonl_path: unavailable://in-session
    role: worker