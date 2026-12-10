---
candidate_id: C-20261210T132952Z-A
status: promoted
source_raw: raw-20261210T132952Z
created_at: 2026-12-10
milestone: M-20261210T132952Z-A
---

# Candidates

## C-20261210T132952Z-A: 修复 freely commands 入口不可达

- candidate_format_version: v2
- title: 修复 `freely commands` 因 bin/commands 缺少执行位而失败
- status: promoted
- design_verdict: 实现偏差（功能已实现但入口不可达，验证只测实现模块未测 CLI）
- anchor_refs:
  - `bin/freely:86`「exec "$ROOT_DIR/bin/commands" "$@"」
  - `docs/system/workspace/scripts/tests/test-command-manifest.py`「spec = importlib.util.spec_from_file_location("command_manifest_under_test", MOD)」
  - `docs/B2-docs/tooling/command-manifest/raw-20261104T080251Z/prd.md`「freely commands --json/--coverage」
  - `git ls-files -s bin/commands` → 100644
- decision_reason: 入口级 bug + 验证盲区两个面必须同时关闭；只改文件模式或只改调用方式都会留下复发路径。
- next_action: B2 物化 I-20261210T132952Z-A，编写覆盖 CLI 入口的 pre-tests，RED→dev→GREEN→PR 全链路。
- revisit_trigger: 若 `freely commands` 在干净 clone 下可正常运行且入口级测试纳入回归，则本 candidate 可收口。
- acceptance_criteria:
  - 干净 clone（无本地 chmod）下 `freely commands` 退出码为 0 且输出含 `"total"`。
  - `git ls-files -s bin/commands` 显示 100755，与 `bin/` 其它入口一致。
  - 新增入口级测试在修复前为 RED、修复后为 GREEN。
- promotion_gate: brainstorms.md §0 完成关键词广搜与锚点引用，二元决策为「继续」，且未被既有 issue 覆盖（平台搜索 github 无重复命中，gitee unknown 记 sync-debt）。
- open_questions: []
- acceptance_reviews:
  - reviewer: self (agent-as-manager，ACP 当日 token 额度耗尽未启用 ACP 角色)
  - mode: direct-review
  - summary: B0 锚点逐字可命中；判定「实现偏差」与 PRD 交付面一致；Option C 改动面与逻辑边界相符，无绕过门禁。
  - verdict: pass
- promoted_issue_id: I-20261210T132952Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/commands-entry/raw-20261210T132952Z/issues/I-20261210T132952Z-A.md
- milestone: M-20261210T132952Z-A
- session_refs:
  - tool: codebuddy
  - session_id: unavailable://current-session
  - jsonl_path: unavailable://not-exposed
  - role: manager
