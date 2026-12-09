---
candidate_id: C-20261209T080531Z-A
status: promoted
source_raw: raw-20261209T080531Z
created_at: 2026-12-09
milestone: M-20261209T080531Z-A
---

## C-20261209T080531Z-A: harness 校验器读组装 effective registry

- candidate_format_version: v2
- title: harness_status / harness_config 改读 tool-registry-query 组装结果，消除「校验器≠运行时」
- status: promoted
- design_verdict: 实现未达标（PR1 显式推迟到 PR2 的校验器对齐缺口未闭合）
- anchor_refs: docs/B2-docs/tooling/acp-tool-config/raw-20261205T071215Z/prd.md:35（「在 PR2 统一对齐」）；implementation-decision-note.md `residual_risk`；tool-registry-query.py::_resolve_registry（4 层 overlay 真源）；t-acp-tool-config-overlay-01.sh（importlib 复用既有可行路径）
- decision_reason: 运行时已通过 tool-registry-query.py 读 4 层组装结果，校验器仍硬编码 REGISTRY_PATH 直读系统 tool-registry.toml，导致自定义 ACP 在 harness-select validate/apply 与 harness-status --strict 下恒报 unknown tool / no ACP adapter。修法为最小接线：校验器复用同一解析真源，不另立实现、不改合并语义。
- next_action: B2 物化 I-20261209T080531Z-A + prd/pre-tests/tasks/code-review
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - `bin/harness-status` 对 overlay 中定义的自定义工具不再报 unknown tool，能解析出 acp.binary / acp.args
  - `bin/harness-select validate --role <role> --slot <custom>-account-<name>` 对自定义工具判定通过
  - `bin/harness-select apply` 对自定义工具 `applied: true`
  - `bin/harness-status --strict` 对自定义工具不再失败
  - 无 overlay 时校验输出与改动前完全一致（无回归）
  - overlay 文件损坏（TOML 语法错）时校验器静默跳过、不崩溃
  - 项目根解析与运行时一致（`FREELY_PROJECT` > cwd 祖先含 `.freely/` > cwd）
  - `tool-registry-query.py` 的 `_merge_registries` 语义与 4 层优先级零改动
- promotion_gate: 上述 acceptance_criteria 在 pre-tests 全绿
- open_questions:
  - 校验器是否需要暴露「本结果来自哪几层 overlay」的诊断输出（当前先不加，保持输出契约不变）
- acceptance_reviews:
  - reviewer: manual
  - mode: subagent
  - summary: 评审 raw issue + B0 设计意图审计，确认属 PR1 显式推迟的 PR2 缺口、方向为最小接线复用解析真源
  - verdict: pass
- promoted_issue_id: I-20261209T080531Z-A
- promoted_issue_path: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/issues/I-20261209T080531Z-A.md
- milestone: M-20261209T080531Z-A
- session_refs: []
