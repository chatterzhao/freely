# Pre-Tests: ACP v2 入口缺失回退
- issue_id: I-20261210T140952Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: SDK 可导入且 v2 入口缺席时不静默 SystemExit，回退 legacy 并输出可操作诊断
- acceptance_target: raw 验收「SDK 可用 + v2 入口缺失 → 角色会话可用且诊断可见」
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- case_design: 临时目录复制 acp-bridge.py + 假 acp 模块、无 v2 入口，运行 --help 断言无裸 SystemExit、有 legacy 诊断、rc=0
- target_environment: fix/raw-20261210T140952Z-acp-bridge-optional
- required_evidence: 输出 OK_NO_SYSTEMEXIT / OK_LEGACY_PATH / OK_DIAGNOSTIC 三行，rc=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/acp-bridge-fallback/raw-20261210T140952Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-acp-bridge-v2-missing-fallback.py
- expected_output: OK_NO_SYSTEMEXIT / OK_LEGACY_PATH / OK_DIAGNOSTIC
- expected_RED_output: FAIL: ACP_SDK_V2_MISSING（基线裸 SystemExit）
- actual_RED_output: AssertionError: hard-failed on missing v2 entry (bare SystemExit)
- actual_output: OK_NO_SYSTEMEXIT / OK_LEGACY_PATH / OK_DIAGNOSTIC
- evidence_file: docs/B2-docs/runtime/acp-bridge-fallback/raw-20261210T140952Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- red_how: fix — 基线 v2 入口缺失时裸 SystemExit("ACP_SDK_V2_MISSING")；修复后回退 legacy 并输出诊断。

## Unit
- acceptance_target: 入口点选路单命令级验证（v2 缺失回退）
- testing_layer: unit
- target_environment: fix/raw-20261210T140952Z-acp-bridge-optional
- required_evidence: AT-001 的 subprocess 断言输出
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/unit/test-acp-bridge-v2-missing-fallback.py` 三行 OK_* 全绿。

## Integration
- acceptance_target: 假 SDK 环境下 acp-bridge.py 入口点实际执行回退，无硬失败
- testing_layer: integration
- target_environment: test-pre-merge-20261210T140952Z-acp-bridge-optional
- required_evidence: AT-001 在 test-pre-merge 工位重跑的证据收据
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 在 dev 工位 green；merge 到 test-pre-merge 工位后重跑，确认 rc=0 且诊断存在。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级，角色会话不再因 v2 入口缺失静默不可用
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据绑定 HEAD
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后，develop 的 acp-bridge.py 含回退逻辑。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本修复只改入口点选路；回退目标是同文件已有 legacy 桥，无外部平台/token 依赖，单元+集成层 AT-001 已覆盖唯一改动面，真实环境无需额外 token 配置。
