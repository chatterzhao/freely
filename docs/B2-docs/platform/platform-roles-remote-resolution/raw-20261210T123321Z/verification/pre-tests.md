# Pre-Tests: feedback 出站写遵循平台能力角色

- issue_id: I-20261210T123321Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: 角色配置下 feedback 传给 adapter 子进程的 env 含 FREELY_PRIMARY_PLATFORM=gitee
- acceptance_target: 隔离 fixture 真跑 cmd_feedback create，stub adapter 捕获 env
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 配置 primary=gitee/intake=github，捕获 adapter 子进程 env
- target_environment: fix/raw-20261210T123321Z-feedback-platform-roles
- required_evidence: AT-001 ok；rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-platform-roles.py at-001
- expected_output: `[ok] AT-001 ...`；rc=0
- expected_RED_output: `[FAIL] AT-001 ... primary=''`
- actual_RED_output: `[FAIL] AT-001 feedback adapter env missing FREELY_PRIMARY_PLATFORM=gitee`（见 red-at-001.log，rc=1）
- actual_output: `[ok] AT-001 ...`；rc=0（见 green-at-001.log）
- evidence_file: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-at-001.log
- red-green-status: green
- status: passed
- red_how: fix — create 路径缺 source_config

### acceptance-AT-002
- id: AT-002
- requirement: 角色配置下 adapter 子进程 env 含 FREELY_INTAKE_PLATFORMS=github
- acceptance_target: 同 AT-001，额外断言 intake env
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 捕获 adapter env 的 FREELY_INTAKE_PLATFORMS
- target_environment: fix/raw-20261210T123321Z-feedback-platform-roles
- required_evidence: AT-002 ok；rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-platform-roles.py at-002
- expected_output: `[ok] AT-002 ...`；rc=0
- expected_RED_output: `[FAIL] AT-002 ... intake=''`
- actual_RED_output: `[FAIL] AT-002 feedback adapter env missing FREELY_INTAKE_PLATFORMS=github`（见 red-at-002.log，rc=1）
- actual_output: `[ok] AT-002 ...`；rc=0（见 green-at-002.log）
- evidence_file: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-at-002.log
- red-green-status: green
- status: passed
- red_how: fix — create 路径缺 source_config

### acceptance-AT-003
- id: AT-003
- requirement: 本地 raw metadata 的 primary_platform 取 FREELY_PRIMARY_PLATFORM（gitee），而非 configured 首项
- acceptance_target: 捕获 create-issue body 的 frontmatter
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 断言 body 含 `primary_platform: gitee`
- target_environment: fix/raw-20261210T123321Z-feedback-platform-roles
- required_evidence: AT-003 ok；rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-platform-roles.py at-003
- expected_output: `[ok] AT-003 ...`；rc=0
- expected_RED_output: `[FAIL] AT-003 ... primary_platform: github`
- actual_RED_output: `[FAIL] AT-003 primary_platform='github' (configured first instead of FREELY_PRIMARY_PLATFORM=gitee)`（见 red-at-003.log，rc=1）
- actual_output: `[ok] AT-003 ...`；rc=0（见 green-at-003.log）
- evidence_file: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-at-003.log
- red-green-status: green
- status: passed
- red_how: fix — primary 取 configured 首项

### acceptance-AT-004
- id: AT-004
- requirement: legacy（未配置角色）语义不变，两平台都创建
- acceptance_target: 无 FREELY_PRIMARY_PLATFORM 的 fixture
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 空角色配置，断言 adapter env primary 空
- target_environment: fix/raw-20261210T123321Z-feedback-platform-roles
- required_evidence: AT-004 ok；rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-at-004.log
- test_command: python3 docs/system/workspace/scripts/tests/test-feedback-platform-roles.py at-004
- expected_output: `[ok] AT-004 ...`；rc=0
- expected_RED_output: 基线通过（回归保护）
- actual_RED_output: 基线通过（回归保护）
- actual_output: `[ok] AT-004 ...`；rc=0（见 green-at-004.log）
- evidence_file: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-at-004.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护

## Unit
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 静态结构（source_config 调用存在且在 adapter 调用前）
- testing_layer: unit
- surface_kind: function
- target_lane: feature-local
- promotion_gate: develop_merge
- target_environment: fix/raw-20261210T123321Z-feedback-platform-roles
- required_evidence: 测试通过
- evidence_level: unit
- artifact_ref: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T123321Z/verification/test-evidence/green-unit.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-feedback-platform-roles.py
- expected_RED_output: `[FAIL] cmd_feedback create calls source_config`（见 red-unit.log，rc=1）
- actual_output: `[ok] ...` 3 条；rc=0（见 green-unit.log）
- red-green-status: green
1. `python3 docs/system/workspace/scripts/tests/unit/test-feedback-platform-roles.py`。

## Integration
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 真跑 cmd_feedback create + stub adapter
- testing_layer: integration
- target_environment: test-pre-merge-20261210T123321Z-feedback-platform-roles
- required_evidence: 测试通过
1. 在 test 工位运行同一测试。

## End-to-End
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: guarded merge receipts
1. 由 guarded PR/merge 收据证明晋级无绕过。

## Real-Environment
- blocker_taxonomy: execution_pending_or_failed
- real_environment_status: pass
- real_environment_reason: 配置/环境变量为 bash 行为，以隔离 fixture 真跑 + guarded merge 收据为证据
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。
