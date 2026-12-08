---
candidate_id: C-20261208T061941Z-A
status: promoted
source_raw: raw-20261208T061941Z
created_at: 2026-12-08
milestone: M-20261208T061941Z-A
---

## C-20261208T061941Z-A: Gitee v5 API 使用矩阵与逐项收敛

- candidate_format_version: v2
- title: 产出 API 使用矩阵，统一通道策略，label 原子化，枚举有界降级，书面评估能力缺口
- milestone: M-20261208T061941Z-A
- status: promoted
- design_verdict: refactor（收敛修复：低性能/易错/不一致实现并存，已有原子端点与实测证据支撑）
- anchor_refs: gitee-issue.py:112-158（api_request Bearer+可配 timeout）, platform-adapter.py:973-988（_api URL token+20s）, platform-adapter.py:855-886（读-改-写 label）, platform-adapter.py:1005-1092（枚举残留）, raw issue「Gitee v5 API 实测能力」节
- decision_reason: 以实测/官方文档为准，薄包装复用策略避免 PR 流程回归；每项改动配契约测试。
- next_action: B2 物化 I-*（platform/gitee-v5-api-governance）→ RED→dev→GREEN→PR。
- revisit_trigger: Gitee v5 端点契约变更或 PR 门禁合并权边界调整时。
- non_goals: 不实现上层 search_all_platform_open_issue；不改 B0/B1 skill；不改 get/list/create/update/comment/delete-comment/close/reopen/delete-branch 语义；不实现 merge_pr/close_pr；不引入 waiver。
- acceptance_criteria:
  - AC-1: 产出 api-usage-matrix.md，逐一列出每个 Gitee 操作方法 → v5 端点 → 当前实现 → 目标实现 → 优先级 → 契约测试点。
  - AC-2: 明确 api_request 与 _api 职责边界；_api 不得把 token 放进 URL，timeout 统一走 request_timeout_secs()（可配），且不破坏 PR 流程。
  - AC-3: 新增 gitee-issue.py label 子命令（add/remove/list/replace）走原子端点；GiteeHandler.add_label/remove_label 改为单次原子写，消除读-改-写；RED→GREEN。
  - AC-4: search 原语保持已落地状态（期望 4，本 raw 不重复实现）。
  - AC-5: ensure_pr / list_open_issues / list_open_issue_records 补短 timeout + fail-fast 降级，无无上限重试；不可替代的枚举在矩阵中书面论证。
  - AC-6: 给出 merge_pr/close_pr 能力缺口的书面结论与依据，不默认实现。
  - AC-7: fail-closed 纪律——读取失败/超时返回 unknown 或明确 error，不把读取失败当无命中/无变更。
  - AC-8: 每个改动的方法配契约测试，覆盖参数形态、JSON 数组/裸 list 解析、分页、超时 fail-closed、与既有 get/list 不回归。
- promotion_gate: B1 自审通过；与 raw issue「期望」逐条一致；拒绝 Option B/C（PR 流程回归 / 竞态未解）。
- open_questions: []
- acceptance_reviews:
  - round: 1
    reviewer: self-review
    mode: inline
    verdict: pass
    summary: 缺口真实（URL token + 20s 硬编码、读-改-写竞态、三处枚举无界、能力缺口未评估）；修复方向与 Swagger 实测一致，边界清晰。
- promoted_issue_id: I-20261208T061941Z-A
- promoted_issue_path: docs/B2-docs/platform/gitee-v5-api-governance/raw-20261208T061941Z/issues/I-20261208T061941Z-A.md
- session_refs:
  - tool: codebuddy-code
  - session_id: current
  - jsonl_path: unavailable://session-api
  - role: worker
