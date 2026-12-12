# Pre-Tests: init 不再传递/宣传不存在的 --ai 参数
- issue_id: I-20261210T082712Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: cmd_init 段内不再出现不存在的 --ai 参数（提示框与内部自调用）
- acceptance_target: raw 验收「--ai 仍被宣传」与「freely:13381 内部自调用 --ai」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 读取真实 freely 源码，截取 cmd_init 段，断言除 start-lead-agent 外不再出现 --ai
- target_environment: fix/raw-20261210T082712Z-init-ai-param
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/init-ai-param/raw-20261210T082712Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-ai-param-01.py
- expected_output: `SUMMARY: 2 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 2 failed`
- actual_RED_output: `SUMMARY: 0 ok, 2 failed`
- actual_output: `SUMMARY: 2 ok, 0 failed`
- evidence_file: docs/B2-docs/cli/init-ai-param/raw-20261210T082712Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 init 提示框/自调用仍传递 --ai

### acceptance-2
- id: AT-002
- requirement: 项目未初始化缺参提示与 reset 提示改用 --tool-adapter <name>
- acceptance_target: raw 验收「--ai 仍被宣传（freely:2572、reset 提示框）」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 读取真实 freely 源码，断言缺参提示与 reset 提示框使用 `--tool-adapter <name>` 而非 `--ai`
- target_environment: fix/raw-20261210T082712Z-init-ai-param
- required_evidence: 测试通过
- evidence_level: integration
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-init-ai-param-01.py
- expected_output: `SUMMARY: 2 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 2 failed`
- actual_RED_output: `SUMMARY: 0 ok, 2 failed`
- actual_output: `SUMMARY: 2 ok, 0 failed`
- evidence_file: docs/B2-docs/cli/init-ai-param/raw-20261210T082712Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- artifact_ref: docs/B2-docs/cli/init-ai-param/raw-20261210T082712Z/verification/test-evidence/acceptance-1.log
- red_how: fix — 基线缺参/reset 提示仍硬编码 --ai

## Unit
- acceptance_target: init 源码静态断言（不再出现 --ai，提示改用 --tool-adapter）
- testing_layer: unit
- target_environment: fix/raw-20261210T082712Z-init-ai-param
- required_evidence: 2 ok, 0 failed
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-init-ai-param-01.py`。

## Integration
- acceptance_target: 真实源码驱动断言覆盖提示框/自调用/缺参提示三处
- testing_layer: integration
- target_environment: fix/raw-20261210T082712Z-init-ai-param
- required_evidence: 2 ok, 0 failed，且 runtime diff 净减行
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-init-ai-param-01.py`，核对 `git diff docs/system/workspace/scripts/runtime/freely` 为净减行。

## End-to-End
- acceptance_target: RED→GREEN 全链路
- testing_layer: end_to_end
- target_environment: test-pre-merge-20261210T082712Z-init-ai-param
- required_evidence: RED=0 ok/2 failed; GREEN=2 ok/0 failed
- blocker_taxonomy: execution_pending_or_failed
1. 基线运行测试（RED），修复后重跑（GREEN），写回 acceptance-1.log。

## Real-Environment
- acceptance_target: 真实 worktree 门禁
- testing_layer: real_environment
- target_environment: fix/raw-20261210T082712Z-init-ai-param
- required_evidence: init --help 不再宣传 --ai 且测试全绿
- real_environment_status: pass
- real_environment_reason: 已在真实 worktree 运行 test-init-ai-param-01.py（2 ok/0 failed），并核对 runtime diff 净减 1 行、行数门禁未因本改动恶化，真实环境验证完成。
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-init-ai-param-01.py` 与 `git diff docs/system/workspace/scripts/runtime/freely`。
