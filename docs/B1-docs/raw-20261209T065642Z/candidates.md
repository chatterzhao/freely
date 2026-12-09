# Candidates

## C-20261209T065642Z-A: init 按 origin 推导平台角色

- candidate_format_version: v2
- title: init 平台角色推导与配置注释对齐
- status: promoted
- decision_reason: origin 是用户选择的可联网权威仓，init 应据此设定 PRIMARY/INTAKE；配置注释与生成逻辑双份维护导致漂移
- next_action: 实现角色推导 + 注释补全 + init-toml 模板底稿；补单测
- revisit_trigger: N/A
- acceptance_criteria:
  - origin=gitee 时 init 写入 PRIMARY=gitee，其余平台写入 INTAKE
  - CI 保持显式配置
  - config.toml.example 角色章节含对比表/生效规则/示例
  - init-toml 无显式值时以模板为底稿
- promotion_gate: B1 判定继续
- open_questions: []
- design_verdict: 实现未完成
- anchor_refs:
  - docs/system/workspace/scripts/runtime/lib/common.sh
  - docs/system/workspace/scripts/runtime/freely
  - docs/system/workspace/scripts/runtime/freely_config.py
  - templates/config.toml.example
- promoted_issue_id: I-20261209T065642Z-A
- promoted_issue_path: docs/B2-docs/config/platform-roles/raw-20261209T065642Z/issues/I-20261209T065642Z-A.md
- milestone: M-20261209T065642Z-A
- session_refs: []
