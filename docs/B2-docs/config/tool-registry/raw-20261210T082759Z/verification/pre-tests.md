# Pre-Tests: tool-registry-query --base-tool 补 Path + 拆失败归因
- issue_id: I-20261210T082759Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `--base-tool` 对合规 slot 不再抛 NameError，返回注册 base_tool
- acceptance_target: raw 验收「补 import Path，合规 slot 正确解析」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 用真实 registry 断言 `cline-account-default` → `cline`、exit 0
- target_environment: fix/raw-20261210T082759Z-tool-registry-path-import
- required_evidence: 输出 `cline` 且退出码 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/runtime/tool-registry-query.py docs/system/workspace/tools/tool-registry.toml --base-tool cline-account-default
- expected_output: `cline`（单行），退出码 0，stderr 为空
- expected_RED_output: `NameError: name 'Path' is not defined`，退出码 1
- actual_RED_output: `NameError: name 'Path' is not defined`，退出码 1
- actual_output: `cline`（单行），退出码 0
- evidence_file: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 `--base-tool` 触发 NameError；补 import 后解析成功

### acceptance-2
- id: AT-002
- requirement: registry 缺失时非零退出并在 stderr 明确报错，不得产生空串被下游误读
- acceptance_target: raw 验收「区分 registry 查询失败与 slot 不合规」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 用不存在的 registry 路径断言非零退出 + `registry file not found` stderr
- target_environment: fix/raw-20261210T082759Z-tool-registry-path-import
- required_evidence: 退出码非 0 且 stderr 含 `registry file not found`
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/runtime/tool-registry-query.py /nonexistent/tool-registry.toml --base-tool cline-account-default; echo EXIT=$?
- expected_output: EXIT=1 且 stderr 含 `ERROR: registry file not found: /nonexistent/tool-registry.toml`
- expected_RED_output: EXIT=1（registry 缺失已能非零退出，此为回归保护）
- actual_RED_output: EXIT=1（基线已非零退出，回归保护）
- actual_output: `ERROR: registry file not found: /nonexistent/tool-registry.toml`，退出码 1
- evidence_file: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护，基线已非零退出属预期

### acceptance-3
- id: AT-003
- requirement: 其它已注册工具解析不回归
- acceptance_target: raw 验收「合规 slot 放行」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 断言 `codex-account-default` → `codex`
- target_environment: fix/raw-20261210T082759Z-tool-registry-path-import
- required_evidence: 输出 `codex` 且退出码 0
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/runtime/tool-registry-query.py docs/system/workspace/tools/tool-registry.toml --base-tool codex-account-default
- expected_output: `codex`（单行），退出码 0
- expected_RED_output: `NameError: name 'Path' is not defined`，退出码 1
- actual_RED_output: `NameError: name 'Path' is not defined`，退出码 1
- actual_output: `codex`（单行），退出码 0
- evidence_file: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- red_how: fix — 回归保护，补 import 前同因 NameError

### acceptance-4
- id: AT-004
- requirement: runtime 校验器把「registry 查询失败」与「slot 命名不合规」分开
- acceptance_target: raw 验收「不要把工具异常降级成用户配置错误」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- case_design: 以破损 registry 断言 `_validate_base_tool_from_slot` 走「registry query failed」分支，打印 `Registry query failed` 而非 `Slot naming convention violation`
- target_environment: fix/raw-20261210T082759Z-tool-registry-path-import
- required_evidence: 输出含 `Registry query failed` 且不含 `Slot naming convention violation`
- evidence_level: integration
- artifact_ref: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/verification/test-evidence/acceptance-4.log
- test_command: bash docs/system/workspace/scripts/tests/test-tool-registry-base-tool.sh
- expected_output: `[ok] registry failure reported`（非 naming violation）
- expected_RED_output: 输出 `Slot naming convention violation`（误报，暴露 bug）
- actual_RED_output: `[FAIL] compliant slot rejected: ... Slot naming convention violation: cline-account-default`
- actual_output: `[ok] compliant slot accepted` / `[ok] registry failure reported` / `[PASS] runtime disambiguates registry failure from naming violation`
- evidence_file: docs/B2-docs/config/tool-registry/raw-20261210T082759Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- red_how: fix — 基线把 NameError 伪装成 naming violation

## Unit
- acceptance_target: query CLI 单函数/单命令级验证（import 修复 + 失败信号）
- testing_layer: unit
- target_environment: fix/raw-20261210T082759Z-tool-registry-path-import
- required_evidence: AT-001 / AT-002 的 subprocess 断言
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/runtime/tool-registry-query.py ...`，AT-001/AT-002 已 green。

## Integration
- acceptance_target: 合规 slot 全链路解析不回归 + runtime 校验器失败归因正确
- testing_layer: integration
- target_environment: test-pre-merge-20261210T082759Z-tool-registry-path-import
- required_evidence: AT-003 / AT-004 的证据收据
- blocker_taxonomy: execution_pending_or_failed
1. AT-003/AT-004 已在 dev 工位 green；待 merge 到 test-pre-merge 工位重跑确认。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T082759Z-tool-registry-path-import → develop merge chain
- required_evidence: guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 guarded PR/merge 收据证明晋级路径无绕过。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 解析为纯字符串/子进程逻辑；slot 校验回归由门禁收据验证
1. 以 test-gate run 的 EVIDENCE_SHA256 作替身证据。