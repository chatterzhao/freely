---
candidate_id: C-20261205T071215Z-A
status: promoted
source_raw: raw-20261205T071215Z
created_at: 2026-12-05
milestone: M-20261205T071215Z-A
---

## C-20261205T071215Z-A: ACP 工具配置 git-untracked 化（custom-tool-registry.toml）

- candidate_format_version: v2
- title: ACP 工具配置改为项目本地 git-untracked custom-tool-registry.toml + 系统 example + 组装
- status: promoted
- design_verdict: 设计不完整（补齐项目本地 custom 层 + 校验器/运行时读组装结果 + init 生成）
- anchor_refs: tool-registry-query.py::_merge_registries（整块覆盖/用户为准）；CONSTITUTION §2（develop 不可改 tracked）；tool-registry.toml（系统支持集合）
- decision_reason: 当前只能 home-global 覆盖，缺项目本地 custom 层；且校验器与运行时对 registry 可见性不一致。用方案 A 避免 stale-override（custom 默认留空，系统默认来自 tracked）。
- next_action: B2 物化 I-20261205T071215Z-A + prd/pre-tests/tasks/code-review
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - `freely init` 生成 git-untracked 的 `custom-tool-registry.toml`（默认空/仅注释），不污染 git
  - 用户可在 `custom-tool-registry.toml` 加/覆盖 `[tool]` 块，运行时 + harness-status 都认（读组装结果），无需改 tracked 文件
  - 组装优先级 system < ~/.freely(home) < 项目 custom，整块去重、custom 为准
  - develop 的 tracked `tool-registry.toml` 零改动
- promotion_gate: 上述 acceptance_criteria 在 pre-tests 全绿
- open_questions:
  - `~/.freely/tool-registry.toml`(home) 层是否后续收敛到项目 custom（本 issue 先保留以兼容）
- acceptance_reviews:
  - reviewer: manual
  - mode: subagent
  - summary: 评审 raw issue + 设计细化评论（custom-tool-registry.toml 方案 A），确认方向正确、避免 stale-override
  - verdict: pass
- promoted_issue_id: I-20261205T071215Z-A
- promoted_issue_path: docs/B2-docs/tooling/custom-tool-registry/raw-20261205T071215Z/issues/I-20261205T071215Z-A.md
- milestone: M-20261205T071215Z-A
- session_refs: []