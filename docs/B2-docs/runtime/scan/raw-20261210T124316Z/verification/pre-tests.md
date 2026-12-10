# Pre-Tests: scan 过滤 prunable 幽灵工位
- issue_id: I-20261210T124316Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: list_all_worktrees 不返回 prunable 或目录不存在的工位
- acceptance_target: raw-20261210T124316Z 验收 2（prunable worktree 被过滤）
- testing_layer: integration
- target_environment: test-pre-merge-20261210T124316Z-scan-prunable-worktree
- required_evidence: 临时 git 仓库中制造真实 prunable 注册，断言过滤结果为空且有效工位保留
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/scan/raw-20261210T124316Z/verification/test-evidence/ACCEPTANCE.md
- test_command: `cd <worktree> && python3 docs/system/workspace/scripts/tests/unit/test-task-lifecycle-scan-prunable.py --only at001`
- expected_output: `[ok] AT001 prunable worktree filtered out` 且 SUMMARY 1 ok
- expected_RED_output: prunable 条目仍出现在 list_all_worktrees 返回中，断言失败
- actual_RED_output: [FAIL] AT001 prunable worktree filtered out — ghost path still in list_all_worktrees
- actual_output: [ok] AT001 prunable worktree filtered out; valid worktree retained
- evidence_file: docs/B2-docs/runtime/scan/raw-20261210T124316Z/verification/test-evidence/ACCEPTANCE.md
- red-green-status: green
- status: pass
- blocker: none
- red_how: 临时 git 仓库 add worktree 后删除目录，制造 git 原生 prunable 注册（非 mock）

### acceptance-2
- id: AT-002
- requirement: find_worktree 不返回幽灵路径，且能找到有效工位
- acceptance_target: raw-20261210T124316Z 验收 2（重复解析收敛）
- testing_layer: integration
- target_environment: test-pre-merge-20261210T124316Z-scan-prunable-worktree
- required_evidence: 幽灵 key 返回 None，有效 key 返回真实存在路径
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/scan/raw-20261210T124316Z/verification/test-evidence/ACCEPTANCE.md
- test_command: `cd <worktree> && python3 docs/system/workspace/scripts/tests/unit/test-task-lifecycle-scan-prunable.py --only at002`
- expected_output: `[ok] AT002 find_worktree ignores ghost and keeps valid worktree`
- expected_RED_output: find_worktree 返回已删除目录路径，断言失败
- actual_RED_output: [FAIL] AT002 find_worktree returned ghost path
- actual_output: [ok] AT002 find_worktree ignores ghost and keeps valid
- evidence_file: docs/B2-docs/runtime/scan/raw-20261210T124316Z/verification/test-evidence/ACCEPTANCE.md
- red-green-status: green
- status: pass
- blocker: none
- red_how: 同一临时 git 仓库，两个 key（幽灵/有效）对比

### acceptance-3
- id: AT-003
- requirement: 真实项目含 prunable 注册时，scan 的 ready 批次不含该 key
- acceptance_target: raw-20261210T124316Z 验收 1
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T124316Z-scan-prunable-worktree
- required_evidence: `freely task-source-scan --json` 的 items 中不存在幽灵 key，且清理注册后 scan 正常
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/scan/raw-20261210T124316Z/verification/test-evidence/ACCEPTANCE.md
- test_command: `bash <e2e script that adds a prunable worktree with fake key 20990101T000000Z, runs task-source-scan --json, asserts ghost key absent, then git worktree prune>`
- expected_output: 幽灵 key 不在 items；prune 后 scan rc=0
- expected_RED_output: 幽灵 key 出现在 items（station=收口 ready=true）
- actual_RED_output: ghost_items: 1 — scan emitted raw-20990103T000000Z as ready item
- actual_output: ghost_items: 0 — scan no longer emits the prunable ghost key
- evidence_file: docs/B2-docs/runtime/scan/raw-20261210T124316Z/verification/test-evidence/ACCEPTANCE.md
- red-green-status: green
- status: pass
- blocker: none
- red_how: 在真实项目临时创建并移除 worktree 目录，制造 git 原生 prunable 注册后跑完整 scan

## Unit
- acceptance_target: porcelain 解析对 prunable 行的识别与路径存在性校验
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 测试脚本内断言 list_all_worktrees 返回的条目均有真实目录
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `test-task-lifecycle-scan-prunable.py --only at001`（prunable 过滤）
2. 运行 `test-task-lifecycle-scan-prunable.py --only at002`（find_worktree 一致性）

## Integration
- acceptance_target: 临时 git 仓库真实 prunable 注册下两个解析函数行为一致
- testing_layer: integration
- target_environment: test-pre-merge-20261210T124316Z-scan-prunable-worktree
- required_evidence: AT-001/AT-002 断言通过
- blocker_taxonomy: execution_pending_or_failed
1. 同一临时仓库连续运行 at001、at002

## End-to-End
- acceptance_target: 真实项目 scan 不再产出幽灵 ready 任务
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T124316Z-scan-prunable-worktree → develop merge chain
- required_evidence: AT-003 全绿 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 执行 AT-003 端到端脚本

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实临时 git 仓库产生 git 原生 prunable 注册（RED 失败→GREEN 通过）；真实项目 scan 含/不含幽灵 key 已两侧验证
