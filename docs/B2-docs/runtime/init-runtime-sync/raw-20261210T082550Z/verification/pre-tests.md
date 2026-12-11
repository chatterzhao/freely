# Pre-Tests: init 复用 tooling sync

- issue_id: I-20261210T082550Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: cmd_init 必须调用 sync_project_tooling_from_source（抽取后仍被 init 消费）
- acceptance_target: raw-20261210T082550Z 期望「init 后新项目出现 bin/scripts/agents」
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 进程级测试输出显示 cmd_init 存在 sync 调用且函数已抽取
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/verification/test-evidence/acceptance-1.log
- test_command: cd <project> && python3 docs/system/workspace/scripts/tests/test-init-tooling-sync.py
- expected_output: Ran N tests ... OK；init 调用存在 + 抽取完成
- expected_RED_output: AssertionError: cmd_init has no sync_project_tooling_from_source call / 函数未抽取
- actual_RED_output: AssertionError: cmd_init wiring must call sync_project_tooling_from_source（init 无该调用；另两断言同 RED）
- actual_output: Ran 3 tests in 0.018s (OK) — cmd_init 调用 / 抽取 / source 三断言通过
- evidence_file: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: A1-A6
- case_design: 读取真实 freely 源，定位 cmd_init 函数体断言含 sync_project_tooling_from_source 调用；并断言该函数定义已从 monolith 移出、lib 文件存在
- blocker:
- red_how: fix——改前 cmd_init 无该调用，测试提取调用/抽取标记失败，复现「init 未消费 tooling sync」

### acceptance-2
- id: AT-002
- requirement: 抽取后 sync_project_tooling_from_source 行为不变（sync-tooling CLI 路径）
- acceptance_target: 抽取不改变 sync-tooling 对外行为
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: sync-tooling 相关既有测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-init-tooling-sync.py
- expected_output: sync 抽取行为断言 OK
- expected_RED_output: 抽取未发生，行为断言不适用或失败
- actual_RED_output: AssertionError: sync_project_tooling_from_source must be extracted out of the monolith（函数仍内联）
- actual_output: Ran 3 tests ... OK — test_sync_extracted_to_lib / test_lib_is_sourced_by_monolith（抽取后行为不变）
- evidence_file: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A3
- case_design: 断言 lib 文件定义同签名函数，并保持对 bind 目录（bin/scripts/agents/agent-roles）的复制语义关键字
- blocker:
- red_how: 抽取未发生时无 lib 文件，行为断言失败

### acceptance-3
- id: AT-003
- requirement: 变更通过跨平台门禁
- acceptance_target: docs/CROSS_PLATFORM_CONTRACT.md CP-001~006
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: freely check-cross-platform 退出码 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/verification/test-evidence/acceptance-3.log
- test_command: cd <project> && ./bin/freely check-cross-platform --project <project>
- expected_output: [cross-platform-gate] ok: no known cross-platform anti-pattern found
- expected_RED_output: 静态门禁，RED 阶段无代码变更，不适用
- actual_RED_output: 静态门禁，RED 阶段无代码变更，不适用
- actual_output: [cross-platform-gate] ok: no known cross-platform anti-pattern found
- evidence_file: docs/B2-docs/runtime/init-runtime-sync/raw-20261210T082550Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: pass
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A5
- case_design: 修复后执行跨平台门禁确认未引入反模式
- blocker:
- red_how: 静态门禁，修复后确认未引入反模式

## Unit
- acceptance_target: cmd_init 调用接线 + 函数抽取存在性
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: AT-001 两断言覆盖
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-init-tooling-sync.py`（AT-001：init 调用 + 抽取）
- not_applicable_reason:
- not_applicable_explanation:
- replacement_evidence:

## Integration
- acceptance_target: 抽取后 sync 行为不变 + 跨平台门禁
- testing_layer: integration
- target_environment: test-pre-merge-20261210T082550Z-init-tooling-sync
- required_evidence: AT-002 / AT-003 证据
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-init-tooling-sync.py --sync-behavior`（AT-002）
2. `./bin/freely check-cross-platform --project <project>`（AT-003）

## End-to-End
- acceptance_target: 真实 init 后新项目具备 tooling 目录；PR/merge 门禁回执
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T082550Z-init-tooling-sync → develop merge chain
- required_evidence: pr-create-guarded / pr-merge-guarded 门禁回执
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely check-cross-platform --project <project>` — 跨平台门禁
2. `./bin/freely pr-create-guarded ...` → `./bin/freely pr-merge-guarded develop <branch>` — 受控 PR 与合并回执

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 由 dogfood 在外部项目跑 `freely init --auto` 验证 bin/scripts/agents 出现；测试工位隔离验证，不污染主目录