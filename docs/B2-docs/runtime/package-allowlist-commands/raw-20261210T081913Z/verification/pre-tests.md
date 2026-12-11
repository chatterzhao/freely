# Pre-Tests: 打包 tools/ 并扩展 parity 门禁
- issue_id: I-20261210T081913Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: runtime 字面引用的 tools 子目录文件未声明时 checker 报 undeclared（fail-closed）
- acceptance_target: raw 修复方向 2「扩展 checker 覆盖被字面路径引用的子目录文件」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: A2,A3
- case_design: 临时项目含 tools/tool-registry.toml、runtime 代码字面引用它、allowlist 无 tools/；调 check() 断言该文件出现在 undeclared
- target_environment: fix-raw-20261210T081913Z-package-tools-allowlist（feature-local）
- required_evidence: 断言 exit 0
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/unit/test-package-tools-parity.py
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-package-tools-parity.py
- expected_output: `all package tools parity assertions passed`，exit 0
- expected_RED_output: undeclared 为空，AssertionError
- actual_RED_output: `AssertionError: tools/tool-registry.toml must be flagged undeclared`
- actual_output: `all package tools parity assertions passed`
- evidence_file: docs/B2-docs/runtime/package-allowlist-commands/raw-20261210T081913Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 修复前 checker 只看顶层文件，undeclared 为空

### acceptance-2
- id: AT-002
- requirement: allowlist 声明 tools/ 后 checker ok=true 且既有 parity 测试不回归
- acceptance_target: raw 修复方向 1「清单增加 tools/」与安装态可用
- testing_layer: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1,A4
- case_design: 真实项目运行 checker --json 断言 ok=true 且 tools 文件在 declared 集合；同时跑既有 package-runtime-file-parity 测试
- target_environment: test-pre-merge-20261210T081913Z-package-tools-allowlist（premerge-integration）
- required_evidence: 全部 exit 0
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/unit/test-package-tools-parity.py
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-package-tools-parity.py
- expected_output: `all package tools parity assertions passed`，exit 0
- expected_RED_output: 真实项目 allowlist 无 tools/，undeclared 非空
- actual_RED_output: `[runtime-file-parity] ... tools/tool-registry.toml missing from allowlist`
- actual_output: `all package tools parity assertions passed`
- evidence_file: docs/B2-docs/runtime/package-allowlist-commands/raw-20261210T081913Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: 修复前真实项目 undeclared 非空

## Unit
- acceptance_target: AT-001 子目录漏声明检出
- testing_layer: unit
- target_environment: fix-raw-20261210T081913Z-package-tools-allowlist
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
- replacement_evidence: acceptance-1-green.log
1. 运行 AT-001 单测，断言未声明的 tools 文件进入 undeclared。

## Integration
- acceptance_target: AT-002 真实项目清单 + 门禁
- testing_layer: integration
- target_environment: test-pre-merge-20261210T081913Z-package-tools-allowlist
- required_evidence: AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
- replacement_evidence: acceptance-2-green.log
1. 运行 AT-002，在真实项目断言 ok=true 且 tools/ 已声明。

## End-to-End
- acceptance_target: 安装态 harness 能找到 tool-registry
- testing_layer: end-to-end
- target_environment: develop → freely-package --activate
- required_evidence: 安装态 docs/system/workspace/tools/tool-registry.toml 存在
- blocker_taxonomy: execution_pending_or_failed
- replacement_evidence: 打包 parity gate 通过（产物含 tools/）
1. 运行 `bin/freely-package --version auto --activate` 后检查安装态 tools/ 目录非空。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实项目 parity checker --json ok=true；allowlist 已含 tools/，安装态打包含 tool-registry.toml 与 .example。
