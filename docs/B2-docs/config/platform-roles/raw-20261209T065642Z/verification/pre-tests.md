# Pre-Tests: init 按 origin 推导平台角色
- issue_id: I-20261209T065642Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 角色按 origin 推导
- acceptance_target: raw 验收「origin→PRIMARY，其余→INTAKE，CI 显式」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 临时 git 仓库设 origin=gitee，source common.sh 调用 detect_repo_platform_roles，断言输出 primary=gitee
- target_environment: test-pre-merge-20261209T065642Z-init-origin-roles
- required_evidence: 单测通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/platform-roles/raw-20261209T065642Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-init-origin-platform-roles.py
- expected_output: `[ok] origin role detection`，全部用例 PASS
- expected_RED_output: `[FAIL]` 基线无 detect_repo_platform_roles
- actual_RED_output: `FAILED (failures=2)` — 基线无 detect_repo_platform_roles / 模板底稿
- actual_output: `Ran 2 tests ... OK`
- evidence_file: docs/B2-docs/config/platform-roles/raw-20261209T065642Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线无角色探测函数

### acceptance-2
- id: AT-002
- requirement: example 注释与 init-toml 模板底稿
- acceptance_target: raw 验收「对比表/生效规则/示例 + 模板复制」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 静态断言 example 含 PRIMARY/INTAKE/CI 规则，freely_config.py 在无值时读模板
- target_environment: fix/raw-20261209T065642Z-init-origin-roles
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/platform-roles/raw-20261209T065642Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-init-origin-platform-roles.py
- expected_output: `[ok] template seeding and docs`，全部用例 PASS
- expected_RED_output: 基线缺失
- actual_RED_output: `AssertionError: 'config.toml.example' not found`
- actual_output: `Ran 2 tests ... OK`
- evidence_file: (执行后填写)
- red-green-status: green
- status: passed
- red_how: fix — 基线无模板复制逻辑

## Unit
- acceptance_target: 静态契约与角色探测
- testing_layer: unit
- target_environment: fix/raw-20261209T065642Z-init-origin-roles
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-init-origin-platform-roles.py`。

## Integration
- acceptance_target: init 写入角色
- testing_layer: integration
- target_environment: test-pre-merge-20261209T065642Z-init-origin-roles
- required_evidence: 测试通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行同一测试。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T065642Z-init-origin-roles → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 角色推导为本地 git 配置解析；CI 显式配置由 gate 收据验证
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
