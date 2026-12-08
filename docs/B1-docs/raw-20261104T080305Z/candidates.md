---
candidate_id: C-20261104T080305Z-A
status: promoted
source_raw: raw-20261104T080305Z
created_at: 2026-11-04
milestone: M-20261104T080305Z-A
---
# Candidates

## C-20261104T080305Z-A: 通用文档迁移与坏数据扫描
- candidate_format_version: v2
- title: freely docs migrate / docs scan 降低 schema 演进成本
- status: promoted
- design_verdict: 实现不完整
- anchor_refs:
  - doc_schema.py / docs_validate.py（schema 单一真源）
  - bin/freely meta「single owner for scaffold/check/sync」
  - test-batch3-migration.py（一次性批量迁移先例）
- decision_reason: 有 schema 校验与一次性脚本，缺通用 migrate（dry-run/分批/回滚）与全量坏数据扫描。
- next_action: B2 → RED → dev → GREEN → PR → merge → wt-close
- revisit_trigger: 若已有通用 migrate 命令或本 scope 被其他 lane 收敛
- non_goals: 不绕过 schema gate；不改既有字段语义；不删除历史实例
- acceptance_criteria:
  - AC-1: freely docs migrate 支持 --field/--from/--to/--dry-run/--limit/--rollback，幂等
  - AC-2: 一次运行给出受影响实例数与文件清单
  - AC-3: freely docs scan 覆盖 B1/B2 全部 md，输出不合规清单
  - AC-4: 迁移后文档通过 schema 校验；补回归测试
- promotion_gate: B2 齐备 + RED 先于实现 + GREEN 全绿
- open_questions: []
- acceptance_reviews:
  - reviewer: self
  - mode: self-review
  - verdict: pass
  - summary: B0 广搜确认无现成通用命令；平台双副本同一 raw；Option C 反设计被排除
- promoted_issue_id: I-20261104T080305Z-A
- promoted_issue_path: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/issues/I-20261104T080305Z-A.md
- milestone: M-20261104T080305Z-A
- session_refs: []
