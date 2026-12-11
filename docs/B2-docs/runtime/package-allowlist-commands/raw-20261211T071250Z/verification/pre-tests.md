# Pre-Tests: 登记 commands.md 到打包清单
- issue_id: I-20261211T071250Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: package-allowlist.txt 显式声明 docs/system/workspace/commands.md，runtime-file-parity 不再报 undeclared
- acceptance_target: raw 验收「install-state refresh 在 pr-merge 后成功」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 运行回归脚本断言 allowlist 含 commands.md 且 parity 检查不再因它中止
- target_environment: fix/raw-20261211T071250Z-commands-allowlist
- required_evidence: 输出 OK_ALLOWLIST_DECLARED / OK_PARITY_NO_UNDECLARED，rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/package-allowlist-commands/raw-20261211T071250Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-package-allowlist-commands.py
- expected_output: OK_ALLOWLIST_DECLARED / OK_PARITY_NO_UNDECLARED
- expected_RED_output: FAIL: commands.md not declared in allowlist
- actual_RED_output: AssertionError: commands.md not declared in allowlist
- actual_output: OK_ALLOWLIST_DECLARED / OK_PARITY_NO_UNDECLARED
- evidence_file: docs/B2-docs/runtime/package-allowlist-commands/raw-20261211T071250Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 allowlist 未声明 commands.md；登记后回归脚本通过。

## Unit
- acceptance_target: allowlist 行存在性单命令验证
- testing_layer: unit
- target_environment: fix/raw-20261211T071250Z-commands-allowlist
- required_evidence: AT-001 的断言输出
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/unit/test-package-allowlist-commands.py` 两行 OK_* 全绿。

## Integration
- acceptance_target: runtime-file-parity 对 commands.md 不再中止打包
- testing_layer: integration
- target_environment: test-pre-merge-20261211T071250Z-commands-allowlist
- required_evidence: AT-001 在 test-pre-merge 工位重跑的证据收据
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 在 dev 工位 green；merge 到 test-pre-merge 后重跑确认。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级，pr-merge 后打包不再中止
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据绑定 HEAD
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后，develop 的 allowlist 含 commands.md。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本修复仅补 allowlist 一行；真实打包链路由 pr-merge 的 install-state refresh 覆盖，AT-001 钉住唯一改动面，无需额外 token 或外部服务。
