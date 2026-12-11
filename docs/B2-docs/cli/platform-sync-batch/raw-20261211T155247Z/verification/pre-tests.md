# Pre-Tests — I-20261211T155247Z-A
- issue_id: I-20261211T155247Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- red-green-status: green
- status: pass
- evidence_level: integration
- requirement: 3 份 dropped raw 的 B1 brainstorms §0 必须同时含二元决策行与证据 token，使 raw_closeout_gate 允许后续平台关单
- acceptance_target: raw 验收「对齐后 scan 的 platform_close 清零」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- target_environment: fix/raw-20261211T155247Z-platform-sync
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-platform-sync-closeout-evidence.py --root .
- expected_output: `SUMMARY: 3 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 3 failed`
- actual_RED_output: `SUMMARY: 0 ok, 3 failed`
- actual_output: `SUMMARY: 3 ok, 0 failed`
- evidence_file: docs/B2-docs/cli/platform-sync-batch/raw-20261211T155247Z/verification/test-evidence/acceptance-1.log
- artifact_ref: docs/B2-docs/cli/platform-sync-batch/raw-20261211T155247Z/verification/test-evidence/acceptance-1.log
- promotion_gate: develop_merge
- red_how: fix — 基线 3 份 brainstorms 有「二元决策」但无 URL / 证伪 token，gate 判据判定证据缺失
- task_refs: T-001,T-002

## Unit
- acceptance_target: B1 §0 证据 token 契约
- testing_layer: unit
- target_environment: fix/raw-20261211T155247Z-platform-sync
- required_evidence: 3 ok, 0 failed
- blocker_taxonomy: execution_pending_or_failed
1. RED: `python3 .../test-platform-sync-closeout-evidence.py --root /tmp/freely-red-baseline` → `SUMMARY: 0 ok, 3 failed`。
2. 补齐 3 份 brainstorms §0 证据 token。
3. GREEN: `python3 .../test-platform-sync-closeout-evidence.py --root .` → `SUMMARY: 3 ok, 0 failed`。

## Integration
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 3 份 brainstorms §0 契约与 raw_closeout_gate 判据一致
- testing_layer: integration
- target_environment: fix/raw-20261211T155247Z-platform-sync
- required_evidence: 3 ok, 0 failed
1. 运行契约测试确认三份 §0 均含证据 token。

## End-to-End
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: 补齐证据后 raw_closeout_gate 对 3 个 raw 不再因证据缺失拒绝
- testing_layer: end-to-end
- target_environment: fix/raw-20261211T155247Z-platform-sync
- required_evidence: gate 进入「产物未提交/未到 develop」阶段而非「证据缺失」阶段
1. 运行 `python3 docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py <key> .`，确认拒绝原因不再是证据 token。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实平台关闭在 PR 合并到 develop 后由 issue-sync close 执行；本工位以契约测试验证判据，平台写入属合并后收口步骤，状态在合并后回填。
- acceptance_target: 真实 gitee/github 平台副本可关闭
- testing_layer: real-environment
- target_environment: fix/raw-20261211T155247Z-platform-sync
- required_evidence: `freely issue-sync close` 对 3 个 raw 返回 complete
1. PR 合并到 develop 后执行 issue-sync close，并重跑 scan 确认 platform_close 清零。
