# Pre-Tests: init --help 与缺参提示修复
- issue_id: I-20261210T082608Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: init help 使用 paths.sh accessor 解析 registry/query 路径
- acceptance_target: raw 验收「registry 路径错误」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 读取真实 init help 源码，断言不再出现 `$SCRIPT_DIR/tool-registry.toml`，且引用 freely_tool_registry_path / freely_tool_registry_query_path
- target_environment: fix/raw-20261210T082608Z-ensure-feedback-platform-config
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/cli/feedback-platform-config/raw-20261210T082608Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-ensure-feedback-platform-config-01.py
- expected_output: `SUMMARY: 3 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 3 failed`
- actual_RED_output: `SUMMARY: 0 ok, 3 failed`
- actual_output: `SUMMARY: 3 ok, 0 failed`
- evidence_file: docs/B2-docs/cli/feedback-platform-config/raw-20261210T082608Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线源码硬编码 $SCRIPT_DIR 路径且缺 accessor 引用

### acceptance-2
- id: AT-002
- requirement: 调用方透传 stderr 且 Windows triplet 有效
- acceptance_target: raw 验收「调用方吞 stderr」与「MINGW triplet 404」
- testing_layer: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-003
- case_design: 在临时 HOME 下用假 uname 运行 init help --dry-run，断言 MINGW 映射为非 unknown triplet；断言 freely 源码调用 ensure_script 的行不含 2>/dev/null
- target_environment: fix/raw-20261210T082608Z-ensure-feedback-platform-config
- required_evidence: 测试通过
- evidence_level: integration
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-ensure-feedback-platform-config-01.py
- expected_output: `SUMMARY: 3 ok, 0 failed`
- expected_RED_output: `SUMMARY: 0 ok, 3 failed`
- actual_RED_output: `SUMMARY: 0 ok, 3 failed`
- actual_output: `SUMMARY: 3 ok, 0 failed`
- evidence_file: docs/B2-docs/cli/feedback-platform-config/raw-20261210T082608Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- artifact_ref: docs/B2-docs/cli/feedback-platform-config/raw-20261210T082608Z/verification/test-evidence/acceptance-1.log
- red_how: fix — 基线无 MINGW 分支且调用方吞 stderr

## Unit
- acceptance_target: init help 路径/输出静态与行为断言
- testing_layer: unit
- target_environment: fix/raw-20261210T082608Z-ensure-feedback-platform-config
- required_evidence: 7 ok, 0 failed
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/unit/test-ensure-feedback-platform-config-01.py`。

## Integration
- acceptance_target: registry accessor 与 query 在真实文件上解析
- testing_layer: integration
- target_environment: fix/raw-20261210T082608Z-ensure-feedback-platform-config
- required_evidence: dry-run 输出 binary 名且 rc=0
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `bash docs/system/workspace/scripts/runtime/init help --tool claude --dry-run`。

## End-to-End
- acceptance_target: RED→GREEN 全链路
- testing_layer: end_to_end
- target_environment: test-pre-merge-20261210T082608Z-ensure-feedback-platform-config
- required_evidence: RED=1 ok/6 failed; GREEN=7 ok/0 failed
- blocker_taxonomy: execution_pending_or_failed
1. 基线运行测试（RED），修复后重跑（GREEN），写回 acceptance-1.log。

## Real-Environment
- acceptance_target: 跨平台门禁
- testing_layer: real_environment
- target_environment: fix/raw-20261210T082608Z-ensure-feedback-platform-config
- required_evidence: check-cross-platform ok
- real_environment_status: pass
- real_environment_reason: 已在真实 worktree 运行 check-cross-platform（ok: no known cross-platform anti-pattern）与 init help --dry-run（rc=0，输出 claude-agent-acp），真实环境验证完成。
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `freely check-cross-platform --project <dev-wt>`。
