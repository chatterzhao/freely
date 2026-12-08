---
candidate_format_version: v2
source_raw: raw-20261205T094556Z
created_at: 2026-12-05
milestone: M-20261205T094556Z-A
---

# Candidates — raw-20261205T094556Z

## C-20261205T094556Z-A: 打包后缓存清理逐项执行且错误可见

- candidate_format_version: v2
- title: 打包后缓存清理逐项执行且错误可见
- status: promoted
- design_verdict: bug
- anchor_refs: `bin/freely-package:219-220`；`docs/system/workspace/scripts/tests/test-obs-ops-backlog.py:202-209`；`docs/B1-docs/raw-20261110T120124Z/issue.md:56,63`
- decision_reason: `find ... -exec rm -rf {} +` 在 MSYS 大环境下报 `environment is too large for exec()` 且被 `2>/dev/null || true` 吞掉，打包卫生断言失败；断言正确，实现未兑现。
- next_action: 清理改为逐项 `-exec ... \;`，去掉吞错；在卫生测试中注入大环境变量形成 RED→GREEN 回归。
- revisit_trigger: 出现第二个依赖批量 `-exec +` 的打包清理路径
- acceptance_criteria:
  - 大环境变量下 `test-obs-ops-backlog.py` 的打包卫生断言为 pass
  - 产物无 `__pycache__` 与 `*.bak.py`，计数与落盘一致
  - 清理失败不再静默（错误信息可见）
  - 最小环境下原有用例仍全 pass
- promotion_gate: RED 证据绑定修复前 HEAD；GREEN 证据绑定修复后 HEAD
- open_questions: []
- acceptance_reviews:
  - reviewer: self-audit
  - mode: local-review
  - summary: 最小复现确认 `find -exec +` 大环境失败、最小环境成功；确认失败被 `|| true` 吞掉；与历史 #4281 验收对照后判定为 bug 而非断言错误
  - verdict: pass
- promoted_issue_id: I-20261205T094556Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/issues/I-20261205T094556Z-A.md
- milestone: M-20261205T094556Z-A
- session_refs: []
