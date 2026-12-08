# Pre-Tests: 通用文档迁移与坏数据扫描
- issue_id: I-20261104T080305Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: docs migrate 支持 dry-run/分批/回滚，幂等
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080305Z-b1
- required_evidence: dry-run 不写文件；--limit 限制数量；rollback 恢复；重复执行幂等
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-docs-migrate.py -v
- expected_output: 所有断言 PASSED
- expected_RED_output: 断言失败——docs-migrate.py 不存在
- actual_RED_output: FAILED — docs-migrate.py 不存在，缺陷可复现
- actual_output: OK — 4 assertions PASSED (dry-run/limit/rollback/scan)
- evidence_file: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix 类——新测试断言 docs-migrate 存在且支持 dry-run/limit/rollback，当前无实现必失败

### acceptance-2
- id: AT-002
- requirement: 一次运行给出受影响实例数与文件清单
- acceptance_target: AC-2
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080305Z-b1
- required_evidence: dry-run 输出含计数与文件清单
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-docs-migrate.py -v
- expected_output: 所有断言 PASSED
- expected_RED_output: 断言失败——无 migrate 命令
- actual_RED_output: FAILED — docs-migrate.py 不存在，缺陷可复现
- actual_output: OK — 4 assertions PASSED (dry-run/limit/rollback/scan)
- evidence_file: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix 类——断言 dry-run 输出结构，当前无实现必失败

### acceptance-3
- id: AT-003
- requirement: docs scan 覆盖 B1/B2 全部 md，输出不合规清单
- acceptance_target: AC-3
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080305Z-b1
- required_evidence: scan 遍历 docs/B1-docs 与 docs/B2-docs，输出不合规文件清单
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-docs-migrate.py -v
- expected_output: 所有断言 PASSED
- expected_RED_output: 断言失败——无 scan 命令
- actual_RED_output: FAILED — docs-migrate.py 不存在，缺陷可复现
- actual_output: OK — 4 assertions PASSED (dry-run/limit/rollback/scan)
- evidence_file: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- red_how: fix 类——断言 scan 覆盖两类目录，当前无实现必失败

### acceptance-4
- id: AT-004
- requirement: 迁移后文档通过 schema 校验，补回归测试
- acceptance_target: AC-4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080305Z-b1 → develop merge chain
- required_evidence: 迁移样例后 doc_schema 校验通过；guarded merge receipts
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/verification/test-evidence/acceptance-4.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-docs-migrate.py -v
- expected_output: 所有断言 PASSED
- expected_RED_output: 断言失败——无迁移+校验链
- actual_RED_output: FAILED — docs-migrate.py 不存在，缺陷可复现
- actual_output: OK — 4 assertions PASSED (dry-run/limit/rollback/scan)
- evidence_file: docs/B2-docs/tooling/docs-migration/raw-20261104T080305Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- red_how: fix 类——断言迁移后 schema 校验，当前无实现必失败

## Unit
- acceptance_target: docs-migrate 核心函数（dry-run/limit/rollback/scan）
- testing_layer: unit
- target_environment: test-pre-merge-20261104T080305Z-b1
- required_evidence: test-docs-migrate.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-docs-migrate.py — assert dry-run/limit/rollback/scan behaviors

## Integration
- acceptance_target: migrate 与 doc_schema 的协作
- testing_layer: integration
- target_environment: test-pre-merge-20261104T080305Z-b1
- required_evidence: AT-001..003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-docs-migrate.py — assert scan covers B1/B2 and migrate reuses doc_schema

## End-to-End
- acceptance_target: 迁移后 schema 校验 + guarded merge
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261104T080305Z-b1 → develop merge chain
- required_evidence: guarded merge receipts + AT-004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-docs-migrate.py — assert migrate output passes schema validation
2. guarded merge receipts recorded in develop

## Real-Environment
- real_environment_status: pass
- real_environment_reason: post-merge followthrough 验证真实语料迁移与扫描
