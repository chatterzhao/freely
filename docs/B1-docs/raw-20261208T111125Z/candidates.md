---
candidate_id: C-20261208T111125Z-A
status: promoted
source_raw: raw-20261208T111125Z
created_at: 2026-12-08
milestone: M-20261208T111125Z-A
---
## C-20261208T111125Z-A: 平台凭据引导与探测统一
- candidate_format_version: v2
- title: 收养 Gitee IL0H31 —— credentials.env.example + credentials-setup + adapter 探测引导
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: Gitee IL0H31 原文；github_credential.py::_candidates；freely_user_env.py::value
- decision_reason: 用户被"token 从哪来、放哪、字段叫什么"卡住；有 token 无 gh 仍被误判不可用。
- next_action: B2 物化 → RED → dev → GREEN → PR。
- revisit_trigger: platform-adapter 探测逻辑或凭据路径真源变更。
- non_goals: 不改 token 存储格式；不引入 OAuth；不强改 feedback 回滚语义（单独 issue 跟踪）。
- acceptance_criteria:
  - AC-1: templates/credentials.env.example 含双平台建 token URL、权限、路径、字段、chmod 600。
  - AC-2: freely credentials-setup 交互脚本存在，隐藏输入、换行安全、写正确路径并设权限。
  - AC-3: GitHub 有 token 无 gh 时可用；Gitee 无 token 时输出 BLOCKING（URL + 权限 + 脚本入口）。
- promotion_gate: self-review pass
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 根因清晰，三条 AC 覆盖 IL0H31 前三节；第四节 feedback 失败语义另立边界。
- promoted_issue_id: I-20261208T111125Z-A
- promoted_issue_path: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/issues/I-20261208T111125Z-A.md
- milestone: M-20261208T111125Z-A
- session_refs:
  - tool: codebuddy
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
