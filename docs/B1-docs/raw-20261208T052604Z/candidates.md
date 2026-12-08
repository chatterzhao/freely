---
candidate_id: C-20261208T052604Z-A
status: promoted
source_raw: raw-20261208T052604Z
created_at: 2026-12-08
milestone: M-20261208T052604Z-A
---
## C-20261208T052604Z-A: wt-claim-decision 退出码契约补齐

- candidate_format_version: v2
- title: wt_claim_decision 三条单返回分支补齐退出码（resume/acquired→0，degraded→1）
- milestone: M-20261208T052604Z-A
- status: promoted
- design_verdict: bug（实现回归，契约已声明但三个分支漏退出码）
- anchor_refs: platform-adapter.py:1310（-> tuple[dict,int]）, platform-adapter.py:1313-1317（docstring 0/3/1 契约）, platform-adapter.py:2594（unpack 2）, test-wt-create-claim-exit.py（exit-code 契约范式）
- decision_reason: 契约已声明二元组，实现三分支漏补；最小修法即补齐，风险最低。
- next_action: B2 物化 I-*（platform/doing-claim-lifecycle）→ RED→dev→GREEN→PR。
- revisit_trigger: doing 认领决策契约再次变更时。
- non_goals: 不重写 doing_status/claim_doing 逻辑；不改 holders/local_owned/claimed 三条 exit=3 路径；不引入 waiver。
- acceptance_criteria:
  - AC-1: resume 分支返回 (dict, 0)。
  - AC-2: acquired 分支返回 (dict, 0)。
  - AC-3: degraded 分支返回 (dict, 1)。
  - AC-4: 新增回归测试断言三路径 CLI 退出码正确且 stdout 为合法 JSON decision。
  - AC-5: 测试接入 bin/test-all。
- promotion_gate: B1 自审通过；与 raw issue「期望」逐条一致。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实（三分支漏退出码 + :2594 强制 unpack），修复方向与契约/docstring 一致。
- promoted_issue_id: I-20261208T052604Z-A
- promoted_issue_path: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261208T052604Z/issues/I-20261208T052604Z-A.md
- milestone: M-20261208T052604Z-A
- session_refs:
  - tool: deepseek-harness
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker