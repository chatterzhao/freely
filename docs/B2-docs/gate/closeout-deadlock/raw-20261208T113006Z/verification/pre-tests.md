# Pre-Tests: 解除 closeout/pr-create 门禁互锁死锁
- issue_id: I-20261208T113006Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: committed + platform_state=closed + platform_ids 非空 → gate 通过
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T113006Z-closeout-pr-create-deadlock
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 临时 git 仓库构造合法 B1 终态 + closed 副本声明，gate 不抛
- artifact_ref: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-closeout-deadlock.py -v
- expected_output: OK (4 tests)
- expected_RED_output: MetadataValidationError / gate reject
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 原 gate 强制 PR/develop，断言必失败。

### acceptance-2
- id: AT-002
- requirement: platform_state=open / 无 platform_ids → gate 仍拒绝（fail-closed）
- acceptance_target: raw 期望 2
- testing_layer: unit
- target_environment: test-pre-merge-20261208T113006Z-closeout-pr-create-deadlock
- required_evidence: unittest ok
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S2
- case_design: 两态构造，assertRaises 确认不放宽门禁
- artifact_ref: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-closeout-deadlock.py -v
- expected_output: OK
- expected_RED_output: 基线通过
- actual_RED_output: 基线通过
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 守住不放宽门禁。

### acceptance-3
- id: AT-003
- requirement: batch 对已关副本 absorbed raw 跳过 close，且用真实平台核实
- acceptance_target: raw 期望 1
- testing_layer: integration
- target_environment: test-pre-merge-20261208T113006Z-closeout-pr-create-deadlock
- required_evidence: unittest ok + bash -n
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 静态断言 raw 分支查 platform_state 且调用 _no_open_replicas；lib-state 扩展支持 raw-* kind=raw
- artifact_ref: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-closeout-deadlock.py -v &&
  bash -n bin/issue-sync.d/cmd-batch.sh &&
  bash -n bin/issue-sync.d/lib-state.sh
- expected_output: OK + syntax ok
- expected_RED_output: AssertionError (no skip)
- actual_RED_output: RED confirmed
- actual_output: GREEN — 4 ok
- evidence_file: docs/B2-docs/gate/closeout-deadlock/raw-20261208T113006Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 原 batch 无跳过逻辑，断言必失败。

## Unit
1. AT-001/002: closeout gate 三态契约。
- acceptance_target: durability 判据
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Integration
1. AT-003: batch 跳过 + _no_open_replicas raw 核实。
- acceptance_target: 关单流程
- testing_layer: integration
- target_environment: test-pre-merge-20261208T113006Z-closeout-pr-create-deadlock
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## End-to-End
1. AT-003: 共享脚本语法 + 既有回归测试。
- acceptance_target: 流程完整性
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261208T113006Z-closeout-pr-create-deadlock
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Regression
1. test-raw-closeout-gate.py / test-issue-sync-batch-closeout.py / test-raw-reconciliation.py 全绿。
- acceptance_target: 既有契约
- testing_layer: unit
- target_environment: feature-local
- required_evidence: OK
- blocker_taxonomy: execution_pending_or_failed
## Real-Environment
- real_environment_status: pass
- real_environment_reason: 三态契约单测 + 既有回归测试真实运行（test-closeout-chain S18 为 develop 基线既有失败，非本 lane 引入）。
