# Pre-Tests: 并发 merge 排队 + dry-run 前置引导
- issue_id: I-20261207T095916Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 活跃锁存在时第二会话按 interval 轮询等待，锁释放后成功获取，waited 正确累计
- acceptance_target: AC-1 并发排队并最终成功
- testing_layer: integration
- target_environment: test-pre-merge-20261207T095916Z-merge-lock-queue
- required_evidence: 测试脚本打印 AT-001 PASS，且 waited >= 1s，elapsed >= 1s
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/merge-lock-queue/raw-20261207T095916Z/verification/test-evidence/at-001.log
- test_command: bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue
- expected_output: [PASS] AT-001 second session waited
- expected_RED_output: [FAIL] AT-001 second session did not queue/acquire behind a live lock
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: feature RED——设计端到端/集成用例：真实启动 pr-merge-guarded 于活跃锁后，当前实现 fail-fast 立即返回 1、无 acquired 输出，故 RED。

### acceptance-2
- id: AT-002
- requirement: 等待超过 MERGE_LOCK_TIMEOUT 明确超时中止，含锁 pid/路径/已等待时长并引导 --dry-run
- acceptance_target: AC-2 超时干净失败 + dry-run 引导
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T095916Z-merge-lock-queue
- required_evidence: 输出含超时字样与 --dry-run 引导，elapsed >= timeout，且活跃锁未被破坏
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/merge-lock-queue/raw-20261207T095916Z/verification/test-evidence/at-002.log
- test_command: bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue
- expected_output: [PASS] AT-002 timed out
- expected_RED_output: [FAIL] AT-002 timeout path missing message/dry-run guidance
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: feature RED——当前实现命中活跃锁立即 return 1，无超时提示与 dry-run 引导，断言必红。

### acceptance-3
- id: AT-003
- requirement: --dry-run 不获取 merge 锁、不产生锁副作用、不等待
- acceptance_target: AC-3 dry-run 只读
- testing_layer: integration
- target_environment: test-pre-merge-20261207T095916Z-merge-lock-queue
- required_evidence: 输出不含 acquired/another-merge，elapsed < timeout，活跃锁 pid 未被改动
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/merge-lock-queue/raw-20261207T095916Z/verification/test-evidence/at-003.log
- test_command: bash docs/system/workspace/scripts/tests/test-pr-merge-lock-queue
- expected_output: [PASS] AT-003 --dry-run acquired no lock
- expected_RED_output: [PASS] AT-003 --dry-run acquired no lock（该断言在 RED/GREEN 均应成立，作为回归保护）
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: feature RED——dry-run 只读语义是既有行为，此用例作为回归保护；RED 阶段期望它本就 PASS。

### acceptance-4
- id: AT-004
- requirement: 消除 dead config——waited 在活跃锁分支真实自增；测试登记进 bin/test-all
- acceptance_target: AC-1/AC-5 dead config 消除 + 测试接入
- testing_layer: unit
- target_environment: feature-raw-20261207T095916Z-merge-lock-queue
- required_evidence: pr-merge-guarded 含 `waited=$((waited` 自增；bin/test-all 中 test-pr-merge-lock-queue 出现 2 次
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree-lifecycle/merge-lock-queue/raw-20261207T095916Z/verification/test-evidence/at-004.log
- test_command: bash -c 'grep -q "waited=\$((waited" docs/system/workspace/scripts/worktree/pr-merge-guarded && [[ $(grep -c test-pr-merge-lock-queue bin/test-all) -eq 2 ]]'
- expected_output: (empty=pass)
- expected_RED_output: nonzero exit（当前无 waited 自增、test-all 未登记）
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- red_how: feature RED——当前实现无 waited 自增、test-all 无登记，断言必红。

## Unit
- acceptance_target: acquire_merge_lock 超时/间隔 env 可覆盖且 waited 自增（AT-004、AT-001 覆盖）
- testing_layer: unit
- target_environment: feature-raw-20261207T095916Z-merge-lock-queue
- required_evidence: AT-001/AT-004 断言通过
- blocker_taxonomy: execution_pending_or_failed

## Integration
- acceptance_target: 真实调用 pr-merge-guarded 在活跃锁下排队（AT-001）、dry-run 无锁（AT-003）
- testing_layer: integration
- target_environment: test-pre-merge-20261207T095916Z-merge-lock-queue
- required_evidence: AT-001/AT-003 断言通过
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
- acceptance_target: 真实 pr-merge-guarded 调用在活跃锁超时后干净中止并给出 --dry-run 引导（AT-002）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T095916Z-merge-lock-queue → develop merge chain
- required_evidence: AT-002 断言通过
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
- real_environment_status: fail
- real_environment_reason: 需在并发多会话场景下由 test-pre-merge/CI 真实运行；当前未到该阶段，标记 fail（未验证）。
