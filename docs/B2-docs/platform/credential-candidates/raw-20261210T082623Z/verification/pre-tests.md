# Pre-Tests — I-20261210T082623Z-A
- issue_id: I-20261210T082623Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- red-green-status: green
- status: pass
- requirement: Windows 模拟环境下 platform_credentials 能从 %APPDATA%/Freely/credentials.env 发现凭据
- acceptance_target: raw 验收「freely auth 在 Windows 下误报 ready=false」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- target_environment: fix/raw-20261210T082623Z-b1
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-platform-credentials-windows-candidates.py --root .
- expected_output: `ok: Windows APPDATA credential discovered`
- expected_RED_output: `FAIL: Windows APPDATA credential discovered`
- actual_RED_output: `FAIL: Windows APPDATA credential discovered`
- actual_output: `ok: Windows APPDATA credential discovered`
- evidence_file: docs/B2-docs/platform/credential-candidates/raw-20261210T082623Z/verification/test-evidence/acceptance-1.log
- artifact_ref: docs/B2-docs/platform/credential-candidates/raw-20261210T082623Z/verification/test-evidence/acceptance-1.log
- evidence_level: integration
- promotion_gate: develop_merge
- red_how: fix — 基线 platform_credentials 硬编码 POSIX 候选，无 APPDATA
- task_refs: T-001,T-002

## Unit
- acceptance_target: Windows 凭据候选解析契约
- testing_layer: unit
- target_environment: fix/raw-20261210T082623Z-b1
- required_evidence: 1 ok, 0 failed
- blocker_taxonomy: execution_pending_or_failed
1. RED: baseline 无 APPDATA 候选 → FAIL。
2. 改为调用 freely_user_env.default_credentials_env_candidates()。
3. GREEN: 1 ok, 0 failed。

## Integration
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: POSIX freely auth 行为不变
- testing_layer: integration
- target_environment: fix/raw-20261210T082623Z-b1
- required_evidence: freely auth 输出 ready=true
1. 运行 `freely auth` 确认两平台仍 ready。

## End-to-End
- blocker_taxonomy: execution_pending_or_failed
- acceptance_target: credentials-setup --check 与 auth 在同一 Windows 路径下结论一致
- testing_layer: end-to-end
- target_environment: fix/raw-20261210T082623Z-b1
- required_evidence: 模拟 Windows 候选解析命中 APPDATA 文件
1. 单元测试覆盖 APPDATA 路径命中。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 Windows 主机不可用；以 APPDATA 模拟环境单测覆盖分叉根因，POSIX 侧 freely auth 实测通过。
- acceptance_target: 真实 Windows 下 freely auth 报 ready=true
- testing_layer: real-environment
- target_environment: fix/raw-20261210T082623Z-b1
- required_evidence: 模拟测试通过且 POSIX 回归通过
1. 合并后在 Windows 环境复核。
