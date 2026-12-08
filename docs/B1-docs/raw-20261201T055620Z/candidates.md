---
candidate_id: C-20261201T055620Z-A
status: promoted
source_raw: raw-20261201T055620Z
created_at: 2026-12-07
milestone: M-20261201T055620Z-A
---

## C-20261201T055620Z-A: guarded_pr_update 检测远端平台漂移并 fail-closed

- candidate_format_version: v2
- title: 新增 detected_git_remote_platforms，guarded_pr_update 在配置遗漏远端平台时显式失败
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: platform-adapter.py:1042-1058（只读配置）；guarded_pr_update:1653；issue「显式报错而不是静默跳过」
- decision_reason: 配置落后时静默单平台且返回全绿误导；加 remote 交叉校验 fail-closed 最小且安全，不改正常路径。
- next_action: B2 物化 I-20261201T055620Z-A：加 detected_git_remote_platforms + guarded_pr_update 漂移失败；新增函数级测试。
- revisit_trigger: 若要自动刷新工位配置（Option C），另开 issue。
- acceptance_criteria:
  - 配置遗漏 git remote 检测到的平台时 guarded_pr_update 返回 success=False 且 error 指明缺失平台。
  - detected_git_remote_platforms 正确从 remote URL 识别 github/gitee。
  - 回归测试 RED 红、修复后绿。
- promotion_gate: 漂移校验 + 测试通过；正常双平台路径不变。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-dogfood-reviewer
    mode: plan-subagent
    summary: 复核 configured_platforms 与 guarded_pr_update，确认缺 remote 交叉校验，Option A 最小安全。
    verdict: pass
- promoted_issue_id: I-20261201T055620Z-A
- promoted_issue_path: docs/B2-docs/platform-sync/platform-config-drift-guard/raw-20261201T055620Z/issues/I-20261201T055620Z-A.md
- milestone: M-20261201T055620Z-A
- session_refs: []
