# Pre-Tests: wt-adopt-pr empty clone url
- issue_id: I-20261212T071022Z-A
- owner_issue: docs/B2-docs/worktree/wt-adopt-pr-empty-clone/raw-20261212T071022Z/issues/I-20261212T071022Z-A.md

## Acceptance Items
### acceptance-1
- id: AT-001
- requirement: 空 head_clone_url 时字段不错位，base_ref 被正确解析
- acceptance_target: 真实 wt-adopt-pr 配 stub adapter 不报 integration-lane 错误
- testing_layer: end-to-end
- target_environment: fix-raw-20261212T071022Z-task-071022
- required_evidence: 测试通过且 base gate 通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/wt-adopt-pr-empty-clone/raw-20261212T071022Z/verification/test-evidence/at-001.log
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- case_design: stub platform-adapter 返回 head_clone_url 为空的 PR，跑真实 wt-adopt-pr。
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr-empty-clone-url.py
- expected_output: ok
- expected_RED_output: PR base 'zhaoquan/freely' is not an integration lane
- actual_RED_output: 修复前 stub 实测 base_ref 左移为 zhaoquan/freely，报 integration-lane 错误。
- actual_output: ok
- evidence_file: docs/B2-docs/worktree/wt-adopt-pr-empty-clone/raw-20261212T071022Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass

## Unit
- acceptance_target: 占位符还原
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 1/1 OK
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. python3 .../test-wt-adopt-pr-empty-clone-url.py → OK。

## Integration
- acceptance_target: 真实脚本与 stub adapter 协同
- testing_layer: integration
- target_environment: feature-local
- required_evidence: FREELY_PLATFORM_ADAPTER stub 生效
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. stub 返回空 clone url，脚本解析成功。

## End-to-End
- acceptance_target: test-pre-merge → develop merge chain
- testing_layer: end-to-end
- target_environment: test-pre-merge
- required_evidence: test-gate run rc=0
- blocker_taxonomy: execution_pending_or_failed
- red-green-status: green
- status: pass
1. freely test-gate run → rc=0。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 wt-adopt-pr 脚本 + stub adapter 1/1 OK。
