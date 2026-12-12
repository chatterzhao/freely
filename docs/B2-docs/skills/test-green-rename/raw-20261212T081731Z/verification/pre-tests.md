# Pre-Tests: GREEN 阶段 skill 命名对称化
- issue_id: I-20261212T081731Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 重命名后新 skill 目录存在、旧目录消失、frontmatter/skill-map 一致、无旧名引用、frontmatter gate 通过
- acceptance_target: raw 验收「目录名/frontmatter name/skill-map 全为 freely-test-GREEN-execution；check-skill-frontmatter 通过；除 .log 外无旧名残留」
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-001,T-002,T-003,T-004,T-006
- case_design: 运行 test-green-skill-rename.sh，断言新目录存在/旧目录消失/frontmatter name/skill-map 映射/git grep 无旧名(排除 .log)/check-skill-frontmatter 通过
- target_environment: test-pre-merge-20261212T081731Z-test-green-skill-rename
- required_evidence: OK_NEW_DIR / OK_OLD_DIR_GONE / OK_FRONTMATTER / OK_SKILLMAP / OK_NO_OLD_REF / OK_FRONTMATTER_GATE / ALL_PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/skills/test-green-rename/raw-20261212T081731Z/verification/test-evidence/acceptance-1.log
- test_command: bash docs/system/workspace/scripts/tests/unit/check-skill/test-green-skill-rename.sh
- expected_output: ALL_PASS
- expected_RED_output: FAIL_NEW_DIR_MISSING
- actual_RED_output: FAIL_NEW_DIR_MISSING / FAIL_OLD_DIR_PRESENT / FAIL_FRONTMATTER / FAIL_SKILLMAP / FAIL_OLD_REF_LEFT / SOME_FAIL (rc=1) —— 见 verification/test-evidence/acceptance-1-red.log
- actual_output: ALL_PASS
- evidence_file: docs/B2-docs/skills/test-green-rename/raw-20261212T081731Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: dev 前旧名仍在 → test-green-skill-rename.sh 输出 FAIL_NEW_DIR_MISSING/FAIL_OLD_REF_LEFT

### acceptance-2
- id: AT-002
- requirement: SKILL.md frontmatter name 与目录名匹配为 freely-test-GREEN-execution
- acceptance_target: frontmatter name 字段正确
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: grep frontmatter name 字段
- target_environment: fix worktree
- required_evidence: name: freely-test-GREEN-execution
- evidence_level: integration
- artifact_ref: docs/B2-docs/skills/test-green-rename/raw-20261212T081731Z/verification/test-evidence/acceptance-2.log
- test_command: grep '^name: freely-test-GREEN-execution' docs/system/workspace/skills/freely-test-GREEN-execution/SKILL.md
- expected_output: name: freely-test-GREEN-execution
- expected_RED_output: (grep 无输出，文件不存在)
- actual_RED_output: FAIL_NEW_DIR_MISSING / FAIL_OLD_DIR_PRESENT / FAIL_FRONTMATTER / FAIL_SKILLMAP / FAIL_OLD_REF_LEFT / SOME_FAIL (rc=1) —— 见 verification/test-evidence/acceptance-1-red.log
- actual_output: name: freely-test-GREEN-execution
- evidence_file: docs/B2-docs/skills/test-green-rename/raw-20261212T081731Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: dev 前旧目录无 GREEN 名 → grep 无匹配

## Unit
- acceptance_target: frontmatter name 与目录一致
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: check-skill-frontmatter ok
- blocker_taxonomy: execution_pending_or_failed
1. `bin/check-skill-frontmatter` 断言目录名==name==loop 注册。

## Integration
- acceptance_target: 全仓库引用一致
- testing_layer: integration
- target_environment: test-pre-merge-20261212T081731Z-test-green-skill-rename
- required_evidence: AT-001 重跑 ALL_PASS
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位重跑 test-green-skill-rename.sh，确认无旧名引用。

## End-to-End
- acceptance_target: 重命名沿 fix→develop 晋级
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据
- blocker_taxonomy: execution_pending_or_failed
1. pr-create→pr-review→pr-merge 后确认 develop 中 skill 目录为 GREEN、skill-map 映射一致、无旧名引用。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯仓库内文件重命名，无外部依赖，可在本地/test 工位验证
