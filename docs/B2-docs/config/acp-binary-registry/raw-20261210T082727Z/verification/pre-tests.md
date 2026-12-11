# Pre-Tests: ACP binary 发现链路修复
- issue_id: I-20261210T082727Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: ensure-acp-binary 使用 paths.sh accessor 解析 registry/query 路径
- acceptance_target: raw 验收「registry 路径错误」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 读取真实 ensure-acp-binary 源码，断言不再出现 `$SCRIPT_DIR/tool-registry.toml`，且引用 freely_tool_registry_path / freely_tool_registry_query_path
- target_environment: fix/raw-20261210T082727Z-ensure-acp-binary-registry
- required_evidence: 测试通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/acp-binary-registry/raw-20261210T082727Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-ensure-acp-binary-registry-01.py
- expected_output: `SUMMARY: 7 ok, 0 failed`
- expected_RED_output: `SUMMARY: 1 ok, 6 failed`
- actual_RED_output: `SUMMARY: 1 ok, 6 failed`
- actual_output: `SUMMARY: 7 ok, 0 failed`
- evidence_file: docs/B2-docs/config/acp-binary-registry/raw-20261210T082727Z/verification/test-evidence/acceptance-1.log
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
- case_design: 在临时 HOME 下用假 uname 运行 ensure-acp-binary --dry-run，断言 MINGW 映射为非 unknown triplet；断言 freely 源码调用 ensure_script 的行不含 2>/dev/null
- target_environment: fix/raw-20261210T082727Z-ensure-acp-binary-registry
- required_evidence: 测试通过
- evidence_level: integration
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-ensure-acp-binary-registry-01.py
- expected_output: `SUMMARY: 7 ok, 0 failed`
- expected_RED_output: `SUMMARY: 1 ok, 6 failed`
- actual_RED_output: `SUMMARY: 1 ok, 6 failed`
- actual_output: `SUMMARY: 7 ok, 0 failed`
- evidence_file: docs/B2-docs/config/acp-binary-registry/raw-20261210T082727Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线无 MINGW 分支且调用方吞 stderr
