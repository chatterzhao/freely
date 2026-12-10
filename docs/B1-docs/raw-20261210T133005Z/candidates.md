# Candidates

## C-20261210T133005Z-A: config schema 接受动态 FREELY_ACP_<TOOL>_BIN 键

- candidate_format_version: v2
- title: 修复 schema 校验误判自定义 ACP 工具的二进制缓存键
- status: promoted
- decision_reason: 运行时按任意工具名派生 FREELY_ACP_<TOOL>_BIN 键，而 config_schema.py 仅静态列举 4 个内置工具键，导致用 overlay 自定义工具（hwcloud）的项目 doctor 报 config_schema: INVALID。
- next_action: config_schema.py 增加模式校验 → pre-test RED→GREEN → pr-create → pr-review → pr-merge → wt-close
- revisit_trigger: N/A（已 promote）
- design_verdict: bug（校验层与运行时契约漂移）
- anchor_refs:
  - docs/system/workspace/scripts/quality/config_schema.py:108-116
  - docs/system/workspace/scripts/runtime/freely:14755
  - docs/system/workspace/scripts/runtime/freely:21514
  - contracts/config/schema.yaml
  - https://github.com/chatterzhao/freely/issues/5342
  - https://gitee.com/zhaoquan/freely/issues/IL1Z8E
- acceptance_criteria:
  - FREELY_ACP_HWCLOUD_BIN = "<path>" 时 config_schema.py 返回 ok（无 unknown key）
  - 不匹配模式的未知键（如 FREELY_ACP_HWCLOUD_FOO）仍报 unknown key，fail-closed 不变
  - 4 个内置键类型错误仍被检出；动态键类型错误也被检出
  - 不改 schema.yaml 键数、不改运行时键派生逻辑
- promotion_gate: B1 判定继续，无覆盖者；运行时契约正确，缺陷仅在校验静态白名单，无反向依赖
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1-audit
  - mode: single-agent
  - summary: 交叉比对运行时动态键派生与 schema 静态白名单，确认单一校验层缺陷，fail-closed 边界不受影响
  - verdict: pass
- promoted_issue_id: I-20261210T133005Z-A
- promoted_issue_path: docs/B2-docs/config/schema-dynamic-acp-bin/raw-20261210T133005Z/issues/I-20261210T133005Z-A.md
- milestone: M-20261210T133005Z-A
- session_refs: []
