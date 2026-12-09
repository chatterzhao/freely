---
candidate_format_version: v2
source_raw: raw-20261205T142407Z
created_at: 2026-12-05
milestone: M-20261205T142407Z-A
---

# Candidates — raw-20261205T142407Z

## C-20261205T142407Z-A: guarded merge 失败关闭投影漂移

- candidate_format_version: v2
- title: guarded merge 失败关闭投影漂移
- status: promoted
- design_verdict: bug
- anchor_refs: `projection_verify.py:175-248`；`pr-merge-guarded:703-815,897-900`；`test-bin-projection.py`
- decision_reason: 084654Z 合并改了 wt-create/wt-close 真源却未刷新 projection.lock，develop 全量 CI 立即失败；缺少合并结果树上的硬门禁。
- next_action: 刷新 projection.lock；在 dry-run 与 staged tree 上调用 canonical verifier；新增 CI_CORE 回归。
- revisit_trigger: 投影验证器或 guarded merge 阶段语义变化
- acceptance_criteria:
  - 当前 develop 漂移可被 `freely projections verify` 稳定复现
  - 修复后 `freely projections verify` rc=0
  - `pr-merge-guarded --dry-run` 与正式 merge staged tree 均校验投影
  - 回归测试从 RED 变 GREEN 且不删弱既有断言
  - 全量 `bin/test-all --ci` 绿
- promotion_gate: RED→GREEN 同一套测试证据绑定 HEAD
- open_questions: []
- acceptance_reviews:
  - reviewer: independent-review
  - mode: manual
  - summary: 漂移已由 develop 基线与 test-bin-projection.py 复现，修复限于 merge gate 与生成器刷新。
  - verdict: pass
- promoted_issue_id: I-20261205T142407Z-A
- promoted_issue_path: docs/B2-docs/gate/projection-refresh/raw-20261205T142407Z/issues/I-20261205T142407Z-A.md
- milestone: M-20261205T142407Z-A
- session_refs: []
