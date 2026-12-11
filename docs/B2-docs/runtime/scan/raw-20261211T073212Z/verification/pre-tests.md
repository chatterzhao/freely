# Pre-Tests: remote claim doing guard
- issue_id: I-20261211T073212Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: list_remote_claimed_keys 从远端分支提取 raw key
- acceptance_target: raw 验收「检查远端 fix/feature 分支，命中则本地打 doing 排除」
- testing_layer: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 用临时 git 仓库造两个远端分支 fix/raw-20260101T000000Z-x 与 feature/raw-20260102T000000Z-y 及无关分支，调用 list_remote_claimed_keys 断言映射正确
- target_environment: test-pre-merge-20261211T073212Z-doing-remote-pr-guard
- required_evidence: T1 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/scan/raw-20261211T073212Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-remote-claim-guard.py
- expected_output: 3/3 passed
- expected_RED_output: T1 FAIL — 函数不存在
- actual_RED_output: T1 FAIL list_remote_claimed_keys missing；T2 FAIL 无 doing 分支；T3 FAIL 无 --include-claimed；0/3 passed
- actual_output: T1 PASS 远端分支映射正确；T2 PASS doing 分支存在；T3 PASS --include-claimed 注册；3/3 passed
- evidence_file: docs/B2-docs/runtime/scan/raw-20261211T073212Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 基线无 list_remote_claimed_keys，import 失败即 FAIL

### acceptance-2
- id: AT-002
- requirement: scan 输出把远端已认领 key 标为 doing 且 ready=false；--include-claimed 可查看
- acceptance_target: raw 验收「命中则本地打 doing 标记并排除，不重复 wt-create」
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 在临时仓库以 mock remote branch 运行 scan 逻辑，断言目标 key 项 doing=true/ready=false；再以 include_claimed=True 运行，断言按原 fresh 路径输出
- target_environment: test-pre-merge-20261211T073212Z-doing-remote-pr-guard
- required_evidence: T2/T3 PASS
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/scan/raw-20261211T073212Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-scan-remote-claim-guard.py
- expected_output: T2/T3 PASS
- expected_RED_output: T2/T3 FAIL — 基线无 doing 标记
- actual_RED_output: T1 FAIL list_remote_claimed_keys missing；T2 FAIL 无 doing 分支；T3 FAIL 无 --include-claimed；0/3 passed
- actual_output: T1 PASS 远端分支映射正确；T2 PASS doing 分支存在；T3 PASS --include-claimed 注册；3/3 passed
- evidence_file: docs/B2-docs/runtime/scan/raw-20261211T073212Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 基线 fresh 分支无条件 ready=true，断言 doing 失败

## Unit
- acceptance_target: 远端分支 raw key 正则提取
- testing_layer: unit
- target_environment: fix/raw-20261211T073212Z-doing-remote-pr-guard
- required_evidence: T1 PASS
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-scan-remote-claim-guard.py

## Integration
- acceptance_target: scan 决策树 doing 分支
- testing_layer: integration
- target_environment: test-pre-merge-20261211T073212Z-doing-remote-pr-guard
- required_evidence: 3/3 PASS
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行同一脚本

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop 合并链
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. guarded PR/merge 收据

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 以真实 git ls-remote 与 scan 输出为证据
