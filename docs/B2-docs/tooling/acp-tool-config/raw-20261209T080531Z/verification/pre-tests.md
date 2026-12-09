# Pre-Tests: harness 校验器读组装 effective registry

- issue_id: I-20261209T080531Z-A
- source_raw: raw-20261209T080531Z
- milestone: M-20261209T080531Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: overlay 中定义的自定义 ACP 工具在 harness-status 中被识别（known=true、capabilities 来自 overlay、无 unknown adapter warning）
- acceptance_target: raw issue 验收「自定义工具在 overlay 中存在时，harness-status 不再报 unknown tool」
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T-1, T-2
- case_design: 临时项目写 .freely/acp-tool-config.toml 定义 [demoacp]（含 acp.binary / adapters.launch_kinds.acp / session），config.toml 设 FREELY_ACP_DEMOACP_BIN=sys.executable，agent-table 用 slot demoacp-apikey-x；隔离 HOME/USERPROFILE + 设 FREELY_PROJECT 后以子进程跑 harness_status.py --project <tmp> --json，断言 roles[0].tool == demoacp、known is True、capabilities.session_new is True、warnings 中无 unknown adapter
- target_environment: fix/raw-20261209T080531Z-harness-validator-overlay
- required_evidence: 子进程 stdout 的 JSON 断言通过，日志落 verification/test-evidence/acceptance-1.log
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py HarnessValidatorOverlayTest.test_custom_tool_visible_in_status -v
- expected_output: OK（Ran 1 test，exit 0）
- expected_RED_output: FAILED (failures=1) —— AssertionError: custom tool 'demoacp' reported known=False / unknown adapter warning present（基线校验器直读系统 registry，overlay 不可见）
- actual_RED_output: FAILED (failures=1) —— AssertionError: custom tool reported unknown: ["unknown adapter 'demoacp' for worker (worker_01); capabilities unknown"]
- actual_output: OK（Ran 1 test，exit 0）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- blocker: (失败时填写) definition_missing | commands_only | evidence_plan_missing | execution_pending_or_failed
- red_how: fix —— 在未改动的 develop 基线上跑同一命令，overlay 中的 demoacp 必然 unknown，测试断言失败即证明 bug 可复现

### acceptance-2
- id: AT-002
- requirement: harness-select validate 对自定义 slot 返回 ok=true，无 unknown tool / no ACP adapter 错误
- acceptance_target: raw issue 验收「bin/harness-select validate 返回 ok: true，capabilities 来自 overlay 声明」
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T-1, T-3
- case_design: 同一隔离环境，以子进程跑 harness_select.py validate --project <tmp> --role worker --slot demoacp-apikey-x --json，断言 ok is True、errors == []、health.acp is True、capabilities.session_new is True
- target_environment: fix/raw-20261209T080531Z-harness-validator-overlay
- required_evidence: JSON 断言通过，日志落 verification/test-evidence/acceptance-2.log
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py HarnessValidatorOverlayTest.test_validate_accepts_custom_slot -v
- expected_output: OK（Ran 1 test，exit 0）
- expected_RED_output: FAILED (failures=1) —— errors 含 "unknown tool: demoacp" 与 "tool has no ACP adapter: demoacp"，health.acp is False
- actual_RED_output: FAILED (failures=1) —— AssertionError: False is not true : ['unknown tool: demoacp', 'tool has no ACP adapter: demoacp', 'missing required capability: session_new', 'missing required capability: tools', 'missing required capability: skills']
- actual_output: OK（Ran 1 test，exit 0）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker: (失败时填写)
- red_how: fix —— 基线上 overlay 不可见，validate 必报 unknown tool，断言失败即 bug 复现

### acceptance-3
- id: AT-003
- requirement: harness-select apply 对自定义 slot 真正写入 agent-table 并 applied=true、留审计与备份
- acceptance_target: raw issue 验收「bin/harness-select apply 能成功写入 agent-table.toml 并留审计」
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T-1, T-3
- case_design: 同一隔离环境，跑 harness_select.py apply --project <tmp> --role worker --slot demoacp-apikey-y --json，断言 applied is True、agent-table.toml 中 worker_slot 变为 demoacp-apikey-y、.freely/run/harness-config-audit.jsonl 新增一条、存在 agent-table.toml.bak-*
- target_environment: fix/raw-20261209T080531Z-harness-validator-overlay
- required_evidence: JSON + 文件内容断言通过，日志落 verification/test-evidence/acceptance-3.log
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py HarnessValidatorOverlayTest.test_apply_writes_custom_slot -v
- expected_output: OK（Ran 1 test，exit 0）
- expected_RED_output: FAILED (failures=1) —— applied is False 且 agent-table.toml 未被修改（apply 因 validate 失败直接短路）
- actual_RED_output: FAILED (failures=1) —— AssertionError: applied=False，errors=['unknown tool: demoacp', 'tool has no ACP adapter: demoacp', ...]，health.acp=False，agent-table.toml 未被修改
- actual_output: OK（Ran 1 test，exit 0）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: pass
- blocker: (失败时填写)
- red_how: fix —— 基线 apply 依赖 validate，validate 报 unknown tool 则 applied=False，断言失败即 bug 复现

### acceptance-4
- id: AT-004
- requirement: harness-status --strict 对自定义工具不再失败（exit 0）
- acceptance_target: raw issue 验收「harness_status --strict 对自定义工具恒失败」被消除
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T-1, T-2
- case_design: 同一隔离环境，跑 harness_status.py --project <tmp> --strict --json，断言 returncode == 0 且 roles[0].binary_status == "ok"
- target_environment: fix/raw-20261209T080531Z-harness-validator-overlay
- required_evidence: 子进程 exit code + JSON 断言通过，日志落 verification/test-evidence/acceptance-4.log
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-4.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py HarnessValidatorOverlayTest.test_strict_passes_for_custom_tool -v
- expected_output: OK（Ran 1 test，exit 0）
- expected_RED_output: FAILED (failures=1) —— 子进程 returncode == 3，roles[0].binary_status == "not_applicable"
- actual_RED_output: FAILED (failures=1) —— AssertionError: 3 != 0（--strict 退出 3），roles[0].binary_status=not_applicable
- actual_output: OK（Ran 1 test，exit 0）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: pass
- blocker: (失败时填写)
- red_how: fix —— 基线 unknown adapter → binary_status=not_applicable → --strict 退出 3

### acceptance-5
- id: AT-005
- requirement: 无 overlay 时校验器读到的 registry 与系统 tool-registry.toml 完全一致（零回归）
- acceptance_target: PRD「不改退化边界：无 overlay 时 registry 与改动前完全相同」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T-2, T-4
- case_design: 隔离 HOME/USERPROFILE（无任何 ~/.freely overlay）并把 FREELY_PROJECT 指向一个不含 .freely/acp-tool-config.toml 的临时目录，分别 import harness_status 与 harness_config，断言 load_registry() / _registry() 的返回与 tomllib 直接读取系统 tool-registry.toml 的结果逐键相等
- target_environment: fix/raw-20261209T080531Z-harness-validator-overlay
- required_evidence: 断言通过，日志落 verification/test-evidence/acceptance-5.log
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-5.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py HarnessValidatorOverlayTest.test_no_overlay_matches_system_registry -v
- expected_output: OK（Ran 1 test，exit 0）
- expected_RED_output: not_applicable —— 该断言在基线上也成立（基线本来就直读系统 registry），不构成 RED；RED 由 AT-001..AT-004 承担，本条是防回归护栏
- actual_RED_output: OK（Ran 1 test）—— 基线同样通过（基线本就直读系统 registry），本条为防回归护栏
- actual_output: OK（Ran 1 test，exit 0）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-5.log
- red-green-status: green
- status: pass
- blocker: (失败时填写)
- red_how: fix —— 回归护栏，RED 阶段记录其「基线亦通过」，GREEN 阶段必须继续通过

### acceptance-6
- id: AT-006
- requirement: 坏 overlay 静默跳过不崩；tool-registry-query.py 缺失时回落直读系统 registry
- acceptance_target: raw issue 验收「坏 overlay（非法 TOML）静默跳过、不崩」+ PRD FR-6
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: T-2, T-4
- case_design: 写一个内容为 "[broken" 的 .freely/acp-tool-config.toml，断言 harness_status --json 仍 exit 0 且系统工具仍可见；再把 tool-registry-query.py 临时改名，断言 load_registry() 回落为系统 registry 且不抛异常
- target_environment: fix/raw-20261209T080531Z-harness-validator-overlay
- required_evidence: 断言通过，日志落 verification/test-evidence/acceptance-6.log
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-6.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py HarnessValidatorOverlayTest.test_corrupt_overlay_is_skipped HarnessValidatorOverlayTest.test_missing_query_module_falls_back -v
- expected_output: OK（Ran 2 tests，exit 0）
- expected_RED_output: test_corrupt_overlay_is_skipped 在基线上同样通过（`_overlay` 已具备坏文件降级）；test_missing_query_module_falls_back 在基线上通过（基线不依赖该模块）。两条均为回归护栏，不构成 RED
- actual_RED_output: OK（Ran 2 tests）—— 基线同样通过（`_overlay` 已具备坏文件降级；基线不依赖 query 模块），本条为防回归护栏
- actual_output: OK（Ran 2 tests，exit 0）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-6.log
- red-green-status: green
- status: pass
- blocker: (失败时填写)
- red_how: fix —— 回归护栏；RED 阶段记录「基线亦通过」，GREEN 阶段必须继续通过（证明新 loader 没有把既有容错改坏）

### acceptance-7
- id: AT-007
- requirement: 在 test-pre-merge 工位上全量跑本 issue 的 AT + 既有 harness 回归，作为 develop 晋级证据
- acceptance_target: promotion_gate=develop_merge 的 lane-bound 证据
- testing_layer: end-to-end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T-5
- case_design: 在 test-pre-merge-20261209T080531Z-* 工位跑 unit/t-harness-validator-overlay-01.py 全量 + 既有 test-harness-status.py / test-harness-config.py / test-harness-role.py，确认本 issue AT 全绿且既有 harness 测试无新增失败（Windows 基线已知失败项：test-harness-status 1 项、test-harness-config 2 项、test-harness-e2e 1 项为环境性失败，不得增加）
- target_environment: test-pre-merge-20261209T080531Z-harness-validator-overlay
- required_evidence: test-gate 在 test-pre-merge 工位绑定 HEAD 的真实执行结果 + owner review 记录
- evidence_level: integration
- artifact_ref: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-7.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/t-harness-validator-overlay-01.py -v
- expected_output: OK（本 issue 全部用例通过，exit 0）
- expected_RED_output: FAILED —— AT-001..AT-004 在基线上必然失败
- actual_RED_output: FAILED (failures=4) —— Ran 7 tests，AT-001..AT-004 在基线上失败
- actual_output: OK（Ran 7 tests，exit 0）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/verification/test-evidence/acceptance-7.log
- red-green-status: green
- status: pass
- blocker: (失败时填写)
- red_how: fix —— 全量跑同一命令，基线上 AT-001..AT-004 失败即证明 bug 可复现

## Unit

- acceptance_target: 校验器 registry loader 的边界行为 —— 坏 overlay 静默跳过、query 模块缺失回落、整块 `[tool]` 覆盖语义不被改写
- testing_layer: unit
- target_environment: fix/raw-20261209T080531Z-harness-validator-overlay
- required_evidence: `test_corrupt_overlay_is_skipped` 与 `test_missing_query_module_falls_back` 通过
- blocker_taxonomy: execution_pending_or_failed

1. `test_corrupt_overlay_is_skipped` —— 非法 TOML overlay 不崩、系统工具仍可见
2. `test_missing_query_module_falls_back` —— `tool-registry-query.py` 不可用时回落直读系统 registry、不抛异常

## Integration

- acceptance_target: 校验器与运行时共享同一份 effective registry；无 overlay 时与改动前完全一致
- testing_layer: integration
- target_environment: fix/raw-20261209T080531Z-harness-validator-overlay
- required_evidence: `test_no_overlay_matches_system_registry` 通过；既有 `test-harness-status.py` / `test-harness-config.py` / `test-harness-role.py` 无新增失败
- blocker_taxonomy: execution_pending_or_failed

1. `test_no_overlay_matches_system_registry` —— 隔离环境下载入结果与系统 `tool-registry.toml` 逐键相等
2. 既有 harness 测试回归（`test-harness-status.py` / `test-harness-config.py` / `test-harness-role.py`）无新增失败

## End-to-End

- acceptance_target: 用户可见行为 —— 自定义 ACP 工具在校验器 CLI 上与系统内置工具同等可用（status / validate / apply / --strict）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261209T080531Z-harness-validator-overlay → develop merge chain
- required_evidence: AT-001..AT-004 子进程 CLI 断言全绿 + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed

1. `harness_status.py --json` 对自定义 slot 报 known=true 且无 unknown adapter warning
2. `harness_select.py validate --json` 对自定义 slot 报 ok=true 且 errors 为空
3. `harness_select.py apply --json` 对自定义 slot 报 applied=true 并落盘 agent-table + 审计
4. `harness_status.py --strict` 对自定义 slot 退出 0

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 已用真实项目配置端到端复核（不是 mock）：`bin/harness-select validate --project D:/code/my-freely/freely --role worker --slot qoder-account-default --json` 返回 `ok=true` / `tool=qoder` / `errors=[]` / `health.acp=true`（改动前为 `unknown tool: qoder` + `tool has no ACP adapter: qoder`）。注意：本机 Windows 无 `os.openpty` / `socket.AF_UNIX`，`acp-bridge.py` 无法真正拉起 ACP server，故 ACP 协议层运行未在本机验证；该缺口属既有平台限制，与本 issue 改动面（校验器 registry 装配点）无关。原说明：真实 ACP 运行时在本机不可用（Windows 无 `os.openpty` / `socket.AF_UNIX`，`acp-bridge.py` 无法启动 ACP server）。本 issue 的改动面仅限校验器的 registry 装配点，不触及 ACP 桥接；真实环境验证改由 AT-001..AT-007 的隔离环境子进程 CLI 端到端用例承担，GREEN 完成后在 test-pre-merge 工位复核后更新本字段。
