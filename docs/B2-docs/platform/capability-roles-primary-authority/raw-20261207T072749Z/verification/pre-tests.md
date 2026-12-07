# Pre-Tests: 平台能力角色（primary / intake / ci）与主仓权威
- issue_id: I-20261207T072749Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: 角色配置 opt-in；未配置时保持今日语义
- acceptance_target: resolve_roles() 解析 4 个环境变量，primary 缺省 None
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: 9 项断言通过（legacy/primary/intake/ci/ci_required/default intake）
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-001
- expected_output: ok 9 项 / SUMMARY: 9 ok, 0 failed
- expected_RED_output: FAIL platform_roles module importable — platform_roles.py missing
- actual_RED_output: FAIL platform_roles module importable — platform_roles.py missing
- actual_output: ok 9 项；SUMMARY: 9 ok, 0 failed
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-001.log
- red-green-status: green
- status: passed
- red_how: 模块不存在时导入失败（RED）；实现后改为环境变量解析断言

### acceptance-AT-002
- id: AT-002
- requirement: 入口仓读失败 = unknown/debt，永不阻塞
- acceptance_target: reconcile() 角色模式下 intake unknown 不 block
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: ok=True 且 debt/degraded 含 github
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-002
- expected_output: ok 3 项
- expected_RED_output: FAIL role-aware reconcile() available — unexpected keyword argument 'primary_platform'
- actual_RED_output: FAIL intake unknown does not block — unavailable
- actual_output: ok intake unknown does not block / recorded as debt / surfaced as degraded
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-002.log
- red-green-status: green
- status: passed
- red_how: 原 reconcile() 不接受 primary_platform 参数

### acceptance-AT-003
- id: AT-003
- requirement: 入口仓内容分叉不是事实
- acceptance_target: reconcile() 角色模式下 intake 不参与基线比较
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: ok=True 且无 github 的 content_diverged
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-003
- expected_output: ok 2 项
- expected_RED_output: FAIL intake divergence does not block
- actual_RED_output: FAIL intake divergence does not block — unavailable
- actual_output: ok 2 项
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-003.log
- red-green-status: green
- status: passed
- red_how: 原模型把每个平台副本都当事实

### acceptance-AT-004
- id: AT-004
- requirement: 主仓缺失 + 入口仓存在 = pending_migration
- acceptance_target: reconcile() 角色模式下 allow + debt；两者皆缺 → block
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: pending_migration=True 且 debt 含 migration；空 replicas → block
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-004.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-004
- expected_output: ok 5 项
- expected_RED_output: FAIL primary missing + intake present => allow
- actual_RED_output: FAIL pending_migration flag set
- actual_output: ok 5 项
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-004.log
- red-green-status: green
- status: passed
- red_how: 原模型对任意 missing 都 hard-block

### acceptance-AT-005
- id: AT-005
- requirement: 主仓不可读 → fail-closed
- acceptance_target: reconcile() 角色模式下 primary unknown → block
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: ok=False 且 decision=block
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-005.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-005
- expected_output: ok 2 项
- expected_RED_output: FAIL primary unreadable => fail-closed
- actual_RED_output: FAIL primary unreadable => block decision
- actual_output: ok 2 项
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-005.log
- red-green-status: green
- status: passed
- red_how: 原模型 unknown 依赖 allow_degraded

### acceptance-AT-006
- id: AT-006
- requirement: 未配置角色时 legacy 行为不变
- acceptance_target: reconcile() 无 primary 参数时所有平台仍为权威
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: unknown → block；allow_degraded → allow；无 pending_migration 字段
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-006.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-006
- expected_output: ok 3 项
- expected_RED_output: (安全断言，修复前后均通过)
- actual_RED_output: ok 3 项
- actual_output: ok 3 项
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-006.log
- red-green-status: green
- status: passed
- red_how: 回归守卫，证明 opt-in 不破坏存量项目

### acceptance-AT-007
- id: AT-007
- requirement: search_raw_issue 非 dict 结果不得静默丢弃
- acceptance_target: platform-adapter.search_raw_issue() 把 None/非 dict 记为 unknown
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: 结果含 intake 且 status=unknown
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-007.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-007
- expected_output: ok 2 项
- expected_RED_output: FAIL non-dict handler result preserved as unknown — {}
- actual_RED_output: FAIL non-dict handler result preserved as unknown — {}
- actual_output: ok 2 项
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-007.log
- red-green-status: green
- status: passed
- red_how: 原实现 if info and isinstance(info, dict) 直接丢弃

### acceptance-AT-008
- id: AT-008
- requirement: 认领只走主仓
- acceptance_target: _claim_platforms() 角色模式下仅返回 primary
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: legacy 返回全部配置平台；role 返回 [gitee]
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-008.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-008
- expected_output: ok 2 项
- expected_RED_output: FAIL role claim covers only primary
- actual_RED_output: FAIL role claim covers only primary — missing attribute
- actual_output: ok 2 项
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-008.log
- red-green-status: green
- status: passed
- red_how: 原 claim_doing 遍历全部 configured_platforms

### acceptance-AT-009
- id: AT-009
- requirement: PR 聚合只要求主仓
- acceptance_target: aggregate_results() 角色模式下忽略入口仓 PR 失败
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: role success=True；legacy success=False
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-009.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-009
- expected_output: ok 4 项
- expected_RED_output: FAIL role PR aggregation ignores intake failure
- actual_RED_output: FAIL role PR aggregation ignores intake failure
- actual_output: ok 4 项
- evidence_file: docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/verification/test-evidence/green-at-009.log
- red-green-status: green
- status: passed
- red_how: 原聚合要求每个已配置平台 equal + PR

## Unit
- acceptance_target: 角色解析 / reconcile 四态 / claim 与 PR 聚合
- testing_layer: unit
- target_environment: feature-raw-20261207T072749Z-primary-intake-issue-only
- required_evidence: AT-001..AT-013 全绿（55 ok / 0 failed）
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py`（证据 green-all.log，2026-12-07 复跑 55 ok / 0 failed）。
2. shell 改动（A8/A9a/A9b/A10a）有源码级守卫（AT-011/012/013）；Git Bash 已通过全路径 `D:/Scoop_Installed_App/Scoop_UserApps/apps/git/current/bin/bash.exe` 可用，运行时验证见 End-to-End / Real-Environment。

## Integration
- acceptance_target: 门禁接线 + 既有 reconcile/PR 测试无回归
- testing_layer: integration
- target_environment: test-pre-merge-20261207T072749Z-primary-intake-issue-only
- required_evidence: raw-reconciliation-gate.py 可导入；既有 4 组相关测试全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py --help`（证据 green-gate-import.log）。
2. 运行 `test-raw-reconciliation.py` / `test-raw-replica-degraded.py` / `test-gh-search-transport-not-missing.py`（均全绿）。

## End-to-End
- acceptance_target: 角色配置下 pr-create/pr-merge 只依赖主仓
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T072749Z-primary-intake-issue-only → develop merge chain
- required_evidence: test-pre-merge 工位全量 CI + guarded PR/review receipts
- blocker_taxonomy: execution_pending_or_failed
- not_applicable_reason: protected_environment_only
- not_applicable_explanation: pr-merge / wt-close 属于受保护分支操作，须在 team-lead 放行后由 guarded 命令执行；Python 侧语义已由 AT-001..009 覆盖，shell/gated 语义由 AT-011..013 与全量 CI 覆盖
- replacement_evidence: green-all.log + green-gate-import.log + test-pre-merge 全量 CI 日志

## Real-Environment
- real_environment_status: fail
- real_environment_reason: Git Bash 已通过全路径可用，test-pre-merge 工位全量 CI 与 guarded PR 证据待补齐（不伪造）；待 CI 与 PR/review 完成后据实更新
