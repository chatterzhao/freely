# Pre-Tests: init 保留式写入（raw-20261210T083332Z）
- issue_id: I-20261210T083332Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 已存在的 .freely/ai-auth 目录在 init 后不被重置
- acceptance_target: AC-ai-auth
- testing_layer: unit
- target_environment: test-pre-merge-20261210T083332Z-init-nondestructive
- required_evidence: unittest OK，断言存在目录保护分支
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 断言 init 段在 cp -r 前检查 _ai_auth_dst 已存在则跳过
- artifact_ref: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-nondestructive.py -v
- expected_output: OK
- expected_RED_output: AssertionError: ai-auth dir guard missing
- actual_RED_output: RED confirmed — verification/test-evidence/at-001.log
- actual_output: GREEN — all 4 unit tests OK; dogfood E2E: ALL HOST ASSETS PRESERVED
- evidence_file: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前源码无条件 rm -rf，新增断言必失败。

### acceptance-2
- id: AT-002
- requirement: 宿主已有 core.hooksPath 不被静默覆盖，非 git 目录给可执行指引
- acceptance_target: AC-hooksPath
- testing_layer: unit
- target_environment: test-pre-merge-20261210T083332Z-init-nondestructive
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: 断言 ensure_repo_hooks_enabled_or_fail 读取现有 hooksPath 并对不同值告警保留，非 git 分支不再裸 exit 1
- artifact_ref: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-nondestructive.py -v
- expected_output: OK
- expected_RED_output: AssertionError: hooksPath guard missing
- actual_RED_output: RED confirmed — verification/test-evidence/at-002.log
- actual_output: GREEN — all 4 unit tests OK; dogfood E2E: ALL HOST ASSETS PRESERVED
- evidence_file: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前源码无条件 git config 且 exit 1，新增断言必失败。

### acceptance-3
- id: AT-003
- requirement: .githooks 下非 hook 文件保持原权限，hook 脚本仍可执行
- acceptance_target: AC-chmod
- testing_layer: unit
- target_environment: test-pre-merge-20261210T083332Z-init-nondestructive
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 断言 chmod 循环只遍历 hook 脚本而非 find -type f 全量
- artifact_ref: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-nondestructive.py -v
- expected_output: OK
- expected_RED_output: AssertionError: full chmod loop still present
- actual_RED_output: RED confirmed — verification/test-evidence/at-003.log
- actual_output: GREEN — all 4 unit tests OK; dogfood E2E: ALL HOST ASSETS PRESERVED
- evidence_file: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前源码对 find -type f 全量 chmod，新增断言必失败。

### acceptance-4
- id: AT-004
- requirement: --force 时 .gitignore 先备份再追加，宿主原内容不丢失
- acceptance_target: AC-gitignore
- testing_layer: unit
- target_environment: test-pre-merge-20261210T083332Z-init-nondestructive
- required_evidence: unittest OK
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S4
- case_design: 断言 --force 分支不再 cat > 覆盖，且存在 .gitignore.freely.bak 备份与追加逻辑
- artifact_ref: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-004.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-nondestructive.py -v
- expected_output: OK
- expected_RED_output: AssertionError: force overwrite still destructive
- actual_RED_output: RED confirmed — verification/test-evidence/at-004.log
- actual_output: GREEN — all 4 unit tests OK; dogfood E2E: ALL HOST ASSETS PRESERVED
- evidence_file: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前 --force 走 cat > 整体重写，新增断言必失败。

### acceptance-5
- id: AT-005
- requirement: 在 dogfood-freely（活动扫码签到项目）实跑 init，四类宿主资产均保留
- acceptance_target: AC-e2e-dogfood
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T083332Z-init-nondestructive
- required_evidence: 端到端脚本输出 ALL HOST ASSETS PRESERVED
- evidence_level: real_env
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S1-S4
- case_design: 复制 dogfood-freely 到临时目录，植入自定义 .gitignore / ai-auth marker / hooksPath / 非 hook 文件权限，运行 freely init --force，逐项断言
- artifact_ref: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-005.log
- test_command: bash docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/e2e-dogfood-init.sh
- expected_output: ALL HOST ASSETS PRESERVED
- expected_RED_output: FAIL: host asset lost
- actual_RED_output: RED confirmed — verification/test-evidence/at-005.log
- actual_output: GREEN — all 4 unit tests OK; dogfood E2E: ALL HOST ASSETS PRESERVED
- evidence_file: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/verification/test-evidence/at-005.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧实现在真实项目副本上会丢失 ai-auth marker、覆盖 hooksPath、改变非 hook 文件权限、重写 .gitignore。

## Unit
1. AT-001/002/003/004: 四个写入点的防护分支契约。
- acceptance_target: 破坏性写入防护
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-002/003: hooksPath 与 hook 权限分支。
- acceptance_target: 宿主配置保留
- testing_layer: integration
- target_environment: test-pre-merge-20261210T083332Z-init-nondestructive
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-005: dogfood-freely 真实项目副本上 init 保留宿主资产。
- acceptance_target: 用户可见行为
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T083332Z-init-nondestructive → develop merge chain
- required_evidence: ALL HOST ASSETS PRESERVED
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 以 dogfood-freely 活动扫码签到项目为宿主执行真实 init，验证四类资产保留
