# Pre-Tests: example 模板与运行时真源 parity
- issue_id: I-20261130T100418Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `config.toml.example` 键集合 == `contracts/config/schema.yaml` 全部键
- acceptance_target: candidate AT1
- testing_layer: integration
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity
- required_evidence: parity 脚本输出 `config.example parity: ok`，0 missing / 0 unknown
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-1.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check config-keys`
- expected_output: `config.example parity: ok (58 keys matched)` + `SUMMARY: ok`
- expected_RED_output: `config.example parity: FAIL missing=6 [AGENT_AI_TOOL_ADAPTER, AGENT_AI_TOOL_ADAPTER_POLICY, AGENT_AI_TOOL_CAPABILITIES, AGENT_AI_TOOL_POLICY, AI_MODEL, AI_REASONING_EFFORT]` + `SUMMARY: 1 failed`
- actual_RED_output: 见 verification/test-evidence/acceptance-red.log（SUMMARY: 0 ok, 6 failed）
- actual_output: config.example parity: ok (58 keys matched) (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 直接以 develop 基线 example 跑 parity 检查，missing=6 证明落后。

### acceptance-2
- id: AT-002
- requirement: 所有 example/模板文本无 `freely feedback --repo` / `--skill` / 幽灵 skill 名
- acceptance_target: candidate AT2
- testing_layer: unit
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity
- required_evidence: parity 脚本输出 `guidance parity: ok` 且扫描文件数 > 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-2.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check guidance`
- expected_output: `guidance parity: ok` + `SUMMARY: ok`
- expected_RED_output: `guidance parity: FAIL AGENTS.md.example:58 --repo` 等 2+ findings
- actual_RED_output: 见 verification/test-evidence/acceptance-red.log（SUMMARY: 0 ok, 6 failed）
- actual_output: guidance parity: ok (5 files) (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 以 develop 基线跑 guidance 扫描，`--repo` 命中即 RED。

### acceptance-3
- id: AT-003
- requirement: `AGENTS.md.example` 覆盖运行时 `AGENTS.md` 全部 H2 章节标题 + 4 个内容锚点
- acceptance_target: candidate AT3
- testing_layer: integration
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity
- required_evidence: 输出 `agents.example parity: ok missing_headings=0 missing_anchors=0`
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-3.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check agents`
- expected_output: `agents.example parity: ok missing_headings=0 missing_anchors=0`
- expected_RED_output: `agents.example parity: FAIL missing_headings>=4 missing_anchors=4`
- actual_RED_output: 见 verification/test-evidence/acceptance-red.log（SUMMARY: 0 ok, 6 failed）
- actual_output: agents.example parity: ok missing_headings=0 missing_anchors=0 (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- red_how: fix — 以 develop 基线比对两份文件的 H2 集合与内容锚点，缺失即 RED。

### acceptance-4
- id: AT-004
- requirement: ai-auth 三份槽位配置 + zshrc alias 结构与 ai-cli 生成逻辑一致
- acceptance_target: candidate AT4
- testing_layer: integration
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity
- required_evidence: 输出 `ai-auth parity: ok` 且 alias 三条均含槽位绑定
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-4.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check ai-auth`
- expected_output: `ai-auth parity: ok (3 configs + 3 aliases)`
- expected_RED_output: `ai-auth parity: FAIL claude=apiKeyHelper/statusLine/hooks opencode=providerConfig codex=approval_policy=auto aliases=unbound`
- actual_RED_output: 见 verification/test-evidence/acceptance-red.log（SUMMARY: 0 ok, 6 failed）
- actual_output: ai-auth parity: ok (3 configs + 3 aliases) (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- red_how: fix — develop 基线三份配置结构与运行时 ai-cli:1445-1454 不一致即 RED。

### acceptance-5
- id: AT-005
- requirement: 全新临时目录复制 example + 填占位符后 config_schema.py rc 0（**不使用 doctor 退出码**）
- acceptance_target: candidate AT5
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity
- required_evidence: 临时项目 `config_schema.py --project <tmp>` rc 0 且输出 `config_schema: ok`
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-5.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check e2e-config`
- expected_output: `e2e config_schema: ok (58 keys)` + `SUMMARY: ok`
- expected_RED_output: `e2e config_schema: FAIL rc=0 missing_optional=[6 keys]`（validator 对可选缺键 fail-open，所以 E2E 断言必须同时检查生成的 config 声明了全部 schema 键）
- actual_RED_output: 见 verification/test-evidence/acceptance-red.log（SUMMARY: 0 ok, 6 failed）
- actual_output: e2e config_schema: ok (58 keys) (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-5.log
- red-green-status: green
- status: passed
- red_how: fix — develop 基线 example 复制到临时项目后 validator 报 INVALID，证明新用户按 example 搭建会失败。

### acceptance-6
- id: AT-006
- requirement: parity 测试接线到 `bin/test-all` 且 `--ci` 子集亦含
- acceptance_target: candidate AT6
- testing_layer: integration
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity
- required_evidence: `test-all` 的 CORE/ci 数组含测试文件名；直接执行测试脚本 rc 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-6.log
- test_command: `grep -q 'test-example-runtime-parity.py' bin/test-all && python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py`
- expected_output: grep 命中且 `SUMMARY: 6 ok, 0 failed`
- expected_RED_output: grep 未命中（测试文件不存在），rc 1
- actual_RED_output: 见 verification/test-evidence/acceptance-red.log（SUMMARY: 0 ok, 6 failed）
- actual_output: wired: ok occurrences=2 (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-6.log
- red-green-status: green
- status: passed
- red_how: fix — develop 基线无此测试文件，grep 未命中即 RED。

## Unit
1. 执行 guidance 静态扫描与 ai-auth 结构/alias 绑定断言（AT-002/AT-004），确认零 findings。
- acceptance_target: guidance 文本扫描（AT-002）与 alias 逐条绑定（AT-004 的一部分）
- testing_layer: unit
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity
- required_evidence: 每条断言输出 ok / FAIL，零 findings
- blocker_taxonomy: execution_pending_or_failed
- test_command: `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check guidance` 与 `--check ai-auth`
- expected_output: `guidance parity: ok (5 files)` / `ai-auth parity: ok (3 configs + 3 aliases)`
- actual_output: guidance parity: ok (5 files) / ai-auth parity: ok (3 configs + 3 aliases) (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-2.log, acceptance-4.log
- status: passed

## Integration
1. 执行 6 类 parity 检查与运行时真源逐项比对，确认全绿并与 `bin/test-all` 接线一致（AT-001/003/004/006）。
- acceptance_target: config 键集合 parity（AT-001）+ AGENTS H2/内容锚点（AT-003）+ ai-auth 结构（AT-004）+ 测试接线（AT-006）
- testing_layer: integration
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity
- required_evidence: `SUMMARY: 6 ok, 0 failed`
- blocker_taxonomy: execution_pending_or_failed
- test_command: `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py`
- expected_output: `SUMMARY: 6 ok, 0 failed`
- actual_output: SUMMARY: 6 ok, 0 failed (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-1.log, acceptance-3.log, acceptance-4.log, acceptance-6.log
- status: passed

## End-to-End
1. 在临时目录复制 example、填占位符，跑 `config_schema.py --project <tmp>` 断言 rc 0（AT-005）。
- acceptance_target: 临时目录复制 example 后 config_schema.py rc 0（AT-005）+ guarded merge receipts（收口阶段补）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261130T100418Z-example-templates-runtime-parity → develop merge chain
- required_evidence: `e2e config_schema: ok (58 keys)`，及其后 pr-merge-guarded 的 receipt
- blocker_taxonomy: execution_pending_or_failed
- test_command: `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check e2e-config`
- expected_output: `e2e config_schema: ok (58 keys)`
- actual_output: e2e config_schema: ok (58 keys) (rc=0)
- evidence_file: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/verification/test-evidence/acceptance-5.log
- status: passed

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本 issue 的产物是 example 模板本身；E2E 在临时目录用真实 validator 判定，不依赖真实凭据与平台。
