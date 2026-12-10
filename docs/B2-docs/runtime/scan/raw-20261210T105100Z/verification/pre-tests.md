# Pre-Tests: task-source-scan 去重 platform-open 项并纠正 station 路由
- issue_id: I-20261210T105100Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `_detect_station` 把 `1c_platform_only` 路由到 `B1_proposed`
- acceptance_target: raw 验收「1c 不再兜底误标收口」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: A1,A3
- case_design: 直接调用 `_detect_station`，对 1c_platform_only 断言 B1_proposed，对 1a_fresh 同断言，对 2b_worktree_not_cleaned 断言收口（回归保护）
- target_environment: fix-raw-20261210T105100Z-scan-platform-dedup（feature-local）
- required_evidence: 单元测试断言通过（全部 exit 0）
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/unit/test-task-lifecycle-scan-station-routing.py
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-task-lifecycle-scan-station-routing.py
- expected_output: `all station-routing assertions passed`，exit 0
- expected_RED_output: `_detect_station` 对 1c_platform_only 返回 `收口`，AssertionError
- actual_RED_output: RED 基线断言失败 `AssertionError: 收口`（见 test-evidence/acceptance-1-red.log）
- actual_output: `all station-routing assertions passed`（见 test-evidence/acceptance-1-green.log）
- evidence_file: docs/B2-docs/runtime/scan/raw-20261210T105100Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 在还原 scan.py 基线下运行新增单测，1c_platform_only 被 `_detect_station` 兜底返回 `收口`，断言失败；恢复修复后全绿

### acceptance-2
- id: AT-002
- requirement: scan 对同一 platform-open 无本地 key 只产出一次且不落 `收口`
- acceptance_target: raw 验收「total/ready 不翻倍、不误派收口」
- testing_layer: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A2,A4
- case_design: 以受控 platform-open issue 跑 scan()，断言该 key 只有一条 item、station=B1_proposed、items 无重复 key、summary.total 等于去重 key 数
- target_environment: test-pre-merge-20261210T105100Z-scan-platform-dedup（premerge-integration）
- required_evidence: 扫描输出断言全部通过，exit 0
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-freely-task-source-scan-dedup.py
- test_command: python3 docs/system/workspace/scripts/tests/test-freely-task-source-scan-dedup.py
- expected_output: `[PASS] AT-002 scan dedup + station routing`，exit 0
- expected_RED_output: 同一 key 出现两次（1a_fresh/B1_proposed + 1c_platform_only/收口）→ AssertionError
- actual_RED_output: RED 基线 `AssertionError: expected exactly 1 item ... got 2`（见 test-evidence/acceptance-2-red.log）
- actual_output: `[PASS] AT-002 scan dedup + station routing (total=1, single=20261210T990001Z, station=B1_proposed)`（见 test-evidence/acceptance-2-green.log）
- evidence_file: docs/B2-docs/runtime/scan/raw-20261210T105100Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 还原 scan.py 基线后同 key 双报（1a_fresh + 1c_platform_only），断言失败；恢复去重后单条且 station 正确

## Unit
- acceptance_target: `_detect_station` 对 1a_fresh/1b_reopen/1c_platform_only/2b_worktree_not_cleaned 的路由分支
- testing_layer: unit
- target_environment: fix-raw-20261210T105100Z-scan-platform-dedup
- required_evidence: 单测断言通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-task-lifecycle-scan-station-routing.py`。

## Integration
- acceptance_target: 端到端跑 scan，输出去重且 station 正确
- testing_layer: integration
- target_environment: test-pre-merge-20261210T105100Z-scan-platform-dedup
- required_evidence: AT-002 脚本断言通过
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行 `python3 docs/system/workspace/scripts/tests/test-freely-task-source-scan-dedup.py`。

## End-to-End
- acceptance_target: develop 真实项目上 scan 全量运行，total 与去重后 key 数一致，无「未开始误标收口」
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T105100Z-scan-platform-dedup → develop merge chain
- required_evidence: guarded merge receipts + scan summary 无翻倍
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过；合并后在 develop 上运行 task-lifecycle-scan 复核 total 不再翻倍。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: scan 为派生视图（代码+平台读取，无副作用写业务数据），受控 platform-open 场景与真实项目同构；以测试与 guarded merge 收据为证据
1. 合并后 post-merge followthrough 在 develop 上复核真实项目 scan 输出。
