# Pre-Tests: pr-merge-push-race run `--` argv fidelity
- issue_id: I-20261211T014924Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `freely pr-merge-push-race run -- <cmd...>` push 前重新 fetch 且 behind 归零，不再误判 force
- acceptance_target: raw 验收「push 前重新 fetch 并受控合并远端 develop」
- testing_layer: end-to-end
- surface_kind: end-to-end
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 同一测试脚本对未修基线与修复工位执行；以 -- bash -c 'python3 -c ... && python3 -c ...' 传入复合命令，断言不超时、rc=0、evidence 写入
- target_environment: test-pre-merge-20261211T014924Z-pr-merge-push-race-double-dash-argv
- required_evidence: 测试脚本全部 PASS，含真实 CLI 执行证据日志
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/merge-guard/raw-20261211T014924Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-merge-push-race-double-dash.py --project <tree>
- expected_output: `SUMMARY: 3 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 3 failed`
- actual_RED_output: 未修 develop 基线：S1/S2/S3 全 FAIL；`SUMMARY: 0 ok, 3 failed`
- actual_output: 修复工位：S1/S2/S3 全 PASS；`SUMMARY: 3 ok, 0 failed`
- evidence_file: docs/B2-docs/git-worktree/merge-guard/raw-20261211T014924Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 未修基线用 `-- bash -c '... && ...'` 会因 `$*` 扁平化挂起/失败

### acceptance-2
- id: AT-002
- requirement: `--command` 仍优先，含空格 argv 保真
- acceptance_target: raw 验收「保持既有 push 语义与门禁」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 断言 --command 存在时 -- 后参数被忽略；断言含空格单参数经 -- 传入后作为单个 argv
- target_environment: test-pre-merge-20261211T014924Z-pr-merge-push-race-double-dash-argv
- required_evidence: test_command rc=0、SUMMARY 全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/git-worktree/merge-guard/raw-20261211T014924Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-pr-merge-push-race-double-dash.py --project <tree>
- expected_output: `SUMMARY: 3 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 3 failed`
- actual_RED_output: 未修 develop 基线：S1/S2/S3 全 FAIL；`SUMMARY: 0 ok, 3 failed`
- actual_output: 修复工位：S1/S2/S3 全 PASS；`SUMMARY: 3 ok, 0 failed`
- evidence_file: docs/B2-docs/git-worktree/merge-guard/raw-20261211T014924Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 未修基线 argv 被拆分导致含空格参数失败

## Unit
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: bin/pr-merge-push-race cmd_run argv 重建逻辑
- testing_layer: unit
- target_environment: fix/raw-20261211T014924Z-pr-merge-push-race-double-dash-argv
- required_evidence: S1/S2/S3 静态断言 PASS
1. `python3 docs/system/workspace/scripts/tests/test-pr-merge-push-race-double-dash.py --project .`

## Integration
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 测试工位上复合命令与含空格参数经 `--` 传入后真实执行
- testing_layer: integration
- target_environment: test-pre-merge-20261211T014924Z-pr-merge-push-race-double-dash-argv
- required_evidence: rc=0、evidence 写入、SUMMARY 3 ok/0 failed
1. `pr-merge-push-race run --worktree <wt> -- bash -c 'python3 -c "print(1)" && python3 -c "print(2)"'`

## End-to-End
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: fix → test-pre-merge → develop 晋级后 CLI 行为生效
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: guarded PR/merge 收据 + develop 上 `--` 执行不挂起
1. pr-create/pr-review/pr-merge 全绿收据

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 CLI `-- bash -c 'python3 -c ... && python3 -c ...'` 实跑 rc=0 且 evidence 写入，非模拟
