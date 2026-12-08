# PRD: 通用文档迁移与坏数据扫描
## Goal
降低 schema 变更对大规模文档语料的放大成本：通用 migrate 命令 + 全量 scan。
## Non-Goals
不绕过 schema gate；不改字段语义；不删历史实例。
## Approach
docs-migrate.py：dry-run 优先、幂等、可回滚、--limit 分批；scan 输出不合规清单；复用 doc_schema。
## Dev-Loop Handoff
pre-tests: verification/pre-tests.md；实现: docs/system/workspace/scripts/quality/docs-migrate.py；验收 AC-1..4 全绿 + guarded merge。
