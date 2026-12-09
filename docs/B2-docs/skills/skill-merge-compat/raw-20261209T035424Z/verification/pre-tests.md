# Pre-Tests: availability-manager SKILL.md references 断链修复
- issue_id: I-20261209T035424Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: SKILL.md 4 处旧名引用改指 references/merged-*.md 真实路径
- acceptance_target: AC-1
- testing_layer: unit
- target_environment: test-pre-merge-20261209T035424Z-availability-manager-refs
- required_evidence: 测试断言 4 个旧名不再出现、4 个 merged-* 均被引用
- evidence_level: integration
- artifact_ref: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-skill-reference-integrity.py -v
- expected_output: 所有断言 PASSED (Ran 3 tests ... OK)
- expected_RED_output: 断言失败——SKILL.md 仍引用旧名 references/provider-setup.md 等
- actual_RED_output: FAILED — 3 tests failed（旧名命中 / merged 引用缺失 / 断链 references/provider-setup.md）
- actual_output: OK — Ran 3 tests ... OK
- evidence_file: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix 类——测试解析 SKILL.md 引用，断言旧名零命中；当前 SKILL.md 仍用旧名，必失败

### acceptance-2
- id: AT-002
- requirement: 每个被引用文件 test -e 通过（引用完整性）
- acceptance_target: AC-2
- testing_layer: integration
- target_environment: test-pre-merge-20261209T035424Z-availability-manager-refs
- required_evidence: 测试遍历 SKILL.md 全部 references/ 相对链接，断言每个文件存在
- evidence_level: integration
- artifact_ref: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-skill-reference-integrity.py -v
- expected_output: 所有断言 PASSED
- expected_RED_output: 断言失败——4 个旧名文件不存在
- actual_RED_output: FAILED — 3 tests failed（旧名命中 / merged 引用缺失 / 断链 references/provider-setup.md）
- actual_output: OK — Ran 3 tests ... OK
- evidence_file: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix 类——测试对每个引用路径做 os.path.exists；旧名文件不存在，必失败

### acceptance-3
- id: AT-003
- requirement: grep 旧名（4 个）在 SKILL.md 零命中
- acceptance_target: AC-3
- testing_layer: unit
- target_environment: test-pre-merge-20261209T035424Z-availability-manager-refs
- required_evidence: 测试断言 4 个旧名字符串均不在 SKILL.md 正文中
- evidence_level: integration
- artifact_ref: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-skill-reference-integrity.py -v
- expected_output: 所有断言 PASSED
- expected_RED_output: 断言失败——旧名仍命中
- actual_RED_output: FAILED — 3 tests failed（旧名命中 / merged 引用缺失 / 断链 references/provider-setup.md）
- actual_output: OK — Ran 3 tests ... OK
- evidence_file: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- red_how: fix 类——测试断言旧名子串零命中；当前命中，必失败

### acceptance-4
- id: AT-004
- requirement: 引用完整性测试覆盖端到端（SKILL.md → references → 文件存在）
- acceptance_target: AC-4
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T035424Z-availability-manager-refs → develop merge chain
- required_evidence: 测试全绿 + guarded merge receipts
- evidence_level: integration
- artifact_ref: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/verification/test-evidence/acceptance-4.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-skill-reference-integrity.py -v
- expected_output: 所有断言 PASSED
- expected_RED_output: 断言失败——断链存在
- actual_RED_output: FAILED — 3 tests failed（旧名命中 / merged 引用缺失 / 断链 references/provider-setup.md）
- actual_output: OK — Ran 3 tests ... OK
- evidence_file: docs/B2-docs/skills/skill-merge-compat/raw-20261209T035424Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- red_how: fix 类——端到端断言从 SKILL.md 解析到文件存在，当前断链必失败

## Unit
- acceptance_target: 引用完整性测试函数（解析/旧名/存在性）
- testing_layer: unit
- target_environment: test-pre-merge-20261209T035424Z-availability-manager-refs
- required_evidence: test-skill-reference-integrity.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-skill-reference-integrity.py — assert no legacy names, merged-* referenced, files exist

## Integration
- acceptance_target: SKILL.md ↔ references 目录一致性
- testing_layer: integration
- target_environment: test-pre-merge-20261209T035424Z-availability-manager-refs
- required_evidence: AT-001..003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-skill-reference-integrity.py — assert all relative links resolve to existing files

## End-to-End
- acceptance_target: SKILL.md 引用解析 + guarded merge
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T035424Z-availability-manager-refs → develop merge chain
- required_evidence: guarded merge receipts + AT-004 全绿
- blocker_taxonomy: execution_pending_or_failed
1. run test-skill-reference-integrity.py — assert full chain green
2. guarded merge receipts recorded in develop

## Real-Environment
- real_environment_status: pass
- real_environment_reason: post-merge 复核 SKILL.md 引用均可解析
