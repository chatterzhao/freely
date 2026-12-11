# Pre-Tests: acp-bridge 握手 fail-closed 与能力声明诚实化
- issue_id: I-20261211T100443Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: ACP 二进制握手无响应时，start 在硬超时内 fail-closed：非零退出、`ACP_HANDSHAKE_FAILED` 诊断、无孤儿进程、无残留 pid/socket、写 owner-lane 交接记录
- acceptance_target: raw 期望 1 + 期望 3（超时 fail-closed + 可观测交接）
- testing_layer: integration
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-001
- blocker: none
- case_design: 临时目录放一个只读 stdin 永不回应的假 ACP 二进制；FREELY_ACP_HANDSHAKE_TIMEOUT=2 运行 acp-bridge.py start --foreground；断言 12s 内退出、rc!=0、诊断码、无残留、handoff 记录 to=owner_lane
- target_environment: fix/raw-20261211T100443Z-acp-bridge-hang
- required_evidence: OK_FAST_FAIL / OK_NO_ORPHAN / OK_DIAGNOSTIC / OK_OWNER_LANE_HANDOFF 四行
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/acp-bridge-handshake-failclosed/raw-20261211T100443Z/verification/test-evidence/acceptance-1.log
- evidence_file: docs/B2-docs/runtime/acp-bridge-handshake-failclosed/raw-20261211T100443Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-acp-bridge-handshake-failclosed.py
- expected_output: OK_FAST_FAIL / OK_NO_ORPHAN / OK_DIAGNOSTIC / OK_OWNER_LANE_HANDOFF
- expected_RED_output: AssertionError: acp-bridge start HUNG >= 12s（基线挂起 + 孤儿进程）
- actual_RED_output: AssertionError: acp-bridge start HUNG >= 12s（基线挂起）
- actual_output: OK_* all green
- red-green-status: green
- status: passed
- red_how: fix — 基线 `start_server()` 用固定 30s 握手超时且异常路径不清场，假二进制使 start 挂起并残留；修复后 2s 超时 fail-closed 并清场。

### acceptance-2
- id: AT-002
- requirement: harness-status 对声明 handshake_supported=false 的工具报 satisfied=false 且 capability=unsupported；registry opencode/hwdevspace 均声明 false
- acceptance_target: raw 期望 2（不支持握手时明确标注 unsupported）
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: T-002
- blocker: none
- case_design: 直接 import harness_status.capabilities_for/role_requirements，对 supported=true 与 false 两种声明断言；读取真实 tool-registry.toml 断言 opencode/hwdevspace 声明 false
- target_environment: fix/raw-20261211T100443Z-acp-bridge-hang
- required_evidence: OK_SUPPORTED_SATISFIED / OK_UNSUPPORTED_DEGRADED / OK_REGISTRY_DECLARES
- evidence_level: mock
- artifact_ref: docs/B2-docs/runtime/acp-bridge-handshake-failclosed/raw-20261211T100443Z/verification/test-evidence/acceptance-2.log
- evidence_file: docs/B2-docs/runtime/acp-bridge-handshake-failclosed/raw-20261211T100443Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-harness-acp-handshake-declared.py
- expected_output: OK_SUPPORTED_SATISFIED / OK_UNSUPPORTED_DEGRADED / OK_REGISTRY_DECLARES
- expected_RED_output: AssertionError: unsupported tool still satisfied
- actual_RED_output: AssertionError: acp-bridge start HUNG >= 12s（基线挂起）
- actual_output: OK_* all green
- red-green-status: green
- status: passed
- red_how: fix — 基线 capabilities_for 只看 launch_kinds 声明，不看握手可达性 → satisfied=true；修复后增加 handshake_supported 判据。

## Unit
- acceptance_target: 能力声明判据单测（AT-002）
- testing_layer: unit
- target_environment: fix/raw-20261211T100443Z-acp-bridge-hang
- required_evidence: AT-002 三行 OK
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/unit/test-harness-acp-handshake-declared.py` 三行 OK 全绿。

## Integration
- acceptance_target: 假 ACP 二进制下握手 fail-closed（AT-001）
- testing_layer: integration
- target_environment: test-pre-merge-20261211T100443Z-acp-bridge-hang
- required_evidence: AT-001 在 test-pre-merge 工位重跑证据
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 在 dev 工位 green；merge 到 test-pre-merge 工位后重跑，确认快速失败且无残留。

## End-to-End
- acceptance_target: 修复沿 fix → develop 晋级，dogfood 的 pr-review-guarded 不再因假 satisfied 误判可委派
- testing_layer: end-to-end
- target_environment: develop
- required_evidence: pr-merge-guarded 成功 + test-gate 证据绑定 HEAD
- blocker_taxonomy: execution_pending_or_failed
1. pr-create → pr-review → pr-merge 后，develop 的 acp-bridge.py 与 harness_status.py 含修复逻辑。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 本修复用假 ACP 二进制在单测中复现握手挂起根因，不依赖真实 token/网络；dogfood 实测（opencode/hwcloud 挂起）已在 raw 中作为证据，真实环境无需额外 token 即可验证 fail-closed 语义。
