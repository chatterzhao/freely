---
candidate_id: C-20261130T150738Z-A
status: promoted
source_raw: raw-20261130T150738Z
created_at: 2026-12-07
milestone: M-20261130T150738Z-A
---

## C-20261130T150738Z-A: 打包缺 tool-boundary-bootstrap 时补齐占位并告警

- candidate_format_version: v2
- title: freely-package 对缺失的 tool-boundary-bootstrap 生成占位并给可操作告警
- status: promoted
- design_verdict: 实现未完成
- anchor_refs:
  - docs/system/workspace/package-allowlist.txt:58-59
  - bin/freely-package:236,243
  - docs/system/workspace/scripts/runtime/freely:6069
  - docs/system/workspace/worktree-seed.toml:33-35
- decision_reason: 文件 gitignored 且仅 set-tool/init 生成；allowlist 却强制要求存在，导致未 init 机器打包必 abort 且无指引。按 issue「生成占位文件 + 不静默」补齐，真实内容仍由 owner 生成器负责，避免第二套真源。
- next_action: B2 物化 I-20261130T150738Z-A，写 pre-tests；dev 改 freely-package + 加回归测试；test 工位验证。
- revisit_trigger: 若 allowlist 新增别的「生成物」条目，复评是否纳入已知生成物集合。
- acceptance_criteria:
  - 缺 `.freely/tool-boundary-bootstrap.md` 时 `freely-package` 生成占位文件、打印 WARNING 指路、打包 rc=0
  - 产物输出包含 `.freely/tool-boundary-bootstrap.md`
  - 其它未知 allowlist 缺失仍 fail-closed abort（不静默成功）
  - 告警文案包含 `freely set-tool` 或 `freely init` 修复命令
- promotion_gate: freely-package 行为改完且回归测试 RED→GREEN；不删 allowlist、不改 seed 契约。
- open_questions: []
- acceptance_reviews:
  - reviewer: self-review
  - mode: inline
  - summary: 生成物缺失应兜底为占位+告警而非阻断；真实生成逻辑仍归 runtime 单一真源。方案不改 allowlist 契约。
  - verdict: pass
- promoted_issue_id: I-20261130T150738Z-A
- promoted_issue_path: docs/B2-docs/runtime/package-bootstrap-guidance/raw-20261130T150738Z/issues/I-20261130T150738Z-A.md
- milestone: M-20261130T150738Z-A
- session_refs:
  - tool: dsh
    session_id: current
    jsonl_path: unavailable://in-session
    role: worker
