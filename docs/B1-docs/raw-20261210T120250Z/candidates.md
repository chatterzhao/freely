# Candidates

## C-20261210T120250Z-A: 让 --project 参与 ACP overlay 解析

- candidate_format_version: v2
- title: harness-status/harness_config 的 registry overlay 解析接收显式 project
- status: promoted
- design_verdict: 实现偏差（validator 接收 project 却未传给 overlay 解析）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/tool-registry-query.py:72
  - docs/system/workspace/scripts/runtime/harness_status.py:44
  - docs/system/workspace/scripts/runtime/harness_config.py:29
- decision_reason: 让显式 project 成为 overlay 解析的一等输入，保持 registry-as-single-truth 与向后兼容，不改角色能力模型
- next_action: B2 物化 I-20261210T120250Z-A，pre-tests 覆盖「显式 project + 不同 cwd + overlay 生效」，dev 同步三个入口并补单测
- revisit_trigger: 若 gate 报字段缺失，回 B1 补齐；若发现 project 传递会改变默认行为，退回并重评
- acceptance_criteria:
  - `_resolve_registry(registry_path, project=...)` 与 `_find_project_root(registry_path, project=...)` 支持显式 project
  - `harness-status --project <root> --json` 从任意 cwd 调用均报告 hwdevspace 三角色 known=true、satisfied=true
  - 未传 project 时行为与旧版一致（cwd 向上查找）
  - 新增 RED 测试在修复前失败、修复后通过
- promotion_gate: B1 判定继续（无覆盖者）；candidate 字段齐全；acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 源码直读三个入口并用 harness-status 从项目外/内各实测一次，确认根因是 project 未透传而非 tool 注册缺失
  - verdict: pass
- promoted_issue_id: I-20261210T120250Z-A
- promoted_issue_path: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/issues/I-20261210T120250Z-A.md
- milestone: M-20261210T120250Z-A
- session_refs: []
