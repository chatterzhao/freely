# Pre-Tests: 迁移后 pr-review 身份解析 fallback

- issue_id: I-20261211T072539Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: owner_lane._home 在 FREELY_HOME 路径失效（无 agent-table.toml）时 fallback 返回 project
- acceptance_target: 迁移后 owner home 解析不再返回失效绝对路径
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 构造临时 project 根，写 FREELY_HOME 为不存在的旧路径，在 project 根放 agent-table.toml，断言 _managers() 回退到 project
- target_environment: feature-local
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/agent-orchestration/reviewer-identity/raw-20261211T072539Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-owner-lane-relocation-fallback.py
- expected_output: `SUMMARY: N ok, 0 failed`
- expected_RED_output: 至少 1 failed（_home 返回旧失效路径）
- actual_RED_output: FAILED (failures=1) — _managers 返回 [] 而非 [manager_01]
- actual_output: OK — 3 ok, 0 failed
- evidence_file: docs/B2-docs/agent-orchestration/reviewer-identity/raw-20261211T072539Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 _home() 无条件返回 config.toml 的 FREELY_HOME，即使路径不存在

### acceptance-2
- id: AT-002
- requirement: FREELY_HOME 有效时 _home() 仍返回该 owner home（回归）
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: FREELY_HOME 指向存在且含 agent-table.toml 的目录，断言 _home() 返回该路径
- target_environment: feature-local
- required_evidence: 测试通过
- evidence_level: mock
- artifact_ref: docs/B2-docs/agent-orchestration/reviewer-identity/raw-20261211T072539Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-owner-lane-relocation-fallback.py
- expected_output: 全部 ok
- actual_output: OK — valid FREELY_HOME 路径仍优先
- evidence_file: docs/B2-docs/agent-orchestration/reviewer-identity/raw-20261211T072539Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed

## Unit
- acceptance_target: owner_lane._managers 的 FREELY_HOME 失效 fallback 判定
- testing_layer: unit
- target_environment: feature-local
- required_evidence: AT-001 输出 OK，3 tests 全绿
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-owner-lane-relocation-fallback.py`。

## Integration
- acceptance_target: pr-review-guarded owner fallback 分支含 primary worktree root 兜底
- testing_layer: integration
- target_environment: premerge-integration
- required_evidence: 静态断言通过；无新增绕过参数
- blocker_taxonomy: execution_pending_or_failed
1. 验证 pr-review-guarded 脚本含 FREELY_HOME→PROJECT_ROOT fallback 分支（静态断言）。

## End-to-End
- acceptance_target: 迁移路径 worktree 的 pr-review 不再因 reviewer identity fail-closed
- testing_layer: end-to-end
- target_environment: premerge-integration → develop merge chain
- required_evidence: guarded PR lifecycle 的 review verdict + merge 收据
- blocker_taxonomy: execution_pending_or_failed
1. guarded PR lifecycle 的 pr-review 不再因 reviewer identity fail-closed（由 review verdict + merge gate 收据证明）。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实迁移路径 worktree 复现 + 临时绕过验证已记录于 raw issue；GREEN/RED 单测绑定真实 owner_lane 模块
