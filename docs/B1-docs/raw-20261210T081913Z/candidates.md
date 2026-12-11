---
candidate_id: C-20261210T081913Z-A
status: promoted
source_raw: raw-20261210T081913Z
created_at: 2026-12-11
milestone: M-20261210T081913Z-A
---

## C-20261210T081913Z-A: 打包 tools/ 并扩展 parity 门禁

- candidate_format_version: v2
- title: allowlist 增加 tools/ + parity checker 覆盖字面引用的子目录文件
- status: promoted
- design_verdict: bug（与 brainstorms.md §0 一致）
- anchor_refs:
  - docs/system/workspace/package-allowlist.txt（无 tools/）
  - docs/system/workspace/scripts/quality/package-runtime-file-parity.py（_tracked_top_level_files / RUNTIME_DIRS）
- decision_reason: 安装态缺 tool-registry 使 harness 完全不可用（P0）；同时补门禁防同类遗漏。
- next_action: B2 物化 → dev 实现 → AT RED→GREEN → guarded PR。
- revisit_trigger: 安装态再次出现被 runtime 字面引用但未打包的子目录文件。
- acceptance_criteria:
  - allowlist 含 `docs/system/workspace/tools/`。
  - parity checker 对「runtime 字面引用但未声明的 tools 子目录文件」报 undeclared；声明后 ok=true。
  - 新增单测 RED→GREEN；既有 parity 测试不回归。
- promotion_gate: 实现 + 测试通过。
- open_questions: []
- acceptance_reviews:
  - reviewer: manual
  - mode: manual
  - summary: B0 确认无同类开放 raw，门禁扩展不弱化既有断言。
  - verdict: pass
- promoted_issue_id: I-20261210T081913Z-A
- promoted_issue_path: docs/B2-docs/runtime/package-allowlist-commands/raw-20261210T081913Z/issues/I-20261210T081913Z-A.md
- milestone: M-20261210T081913Z-A
- session_refs: []
