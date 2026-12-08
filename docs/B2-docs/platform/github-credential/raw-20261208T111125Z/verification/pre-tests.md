# Pre-Tests: 平台凭据引导与探测统一
- issue_id: I-20261208T111125Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: templates/credentials.env.example 含双平台 URL、权限、路径、字段与 chmod 600
- acceptance_target: 用户能自助找到正确的 token 申请入口与写入位置
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 临时仓库文件检查
- required_evidence: 5 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-credentials-setup.py
- expected_output: SUMMARY: 15 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 12 failed
- actual_RED_output: SUMMARY: 0 ok, 12 failed (develop baseline: missing example/script/doctor)
- actual_output: SUMMARY: 15 ok, 0 failed
- evidence_file: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T1
- case_design: 断言 example 含 GITHUB_ACCESS_TOKEN / GITEE_ACCESS_TOKEN / personal_access_tokens / 600 / credentials.env
- red_how: feature — 基线无 example 文件，必 RED。

### acceptance-2
- id: AT-002
- requirement: freely credentials-setup 交互脚本存在且换行安全、隐藏输入、设权限
- acceptance_target: 用户能一键安全写入凭据
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 临时仓库文件检查 + bash -n
- required_evidence: 4 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-credentials-setup.py
- expected_output: SUMMARY: 15 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 12 failed
- actual_RED_output: SUMMARY: 0 ok, 12 failed (develop baseline: missing example/script/doctor)
- actual_output: SUMMARY: 15 ok, 0 failed
- evidence_file: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T2
- case_design: 断言脚本存在、含 read -s、chmod 600、先删同名键再追加、bin/freely 有 dispatch
- red_how: feature — 基线无脚本，必 RED。

### acceptance-3
- id: AT-003
- requirement: GitHub 有 token 无 gh 时探测为可用；Gitee 无 token 时输出 BLOCKING 引导
- acceptance_target: 凭据探测与候选链一致、缺失时有可操作提示
- surface_kind: end_to_end
- target_lane: feature-local
- promotion_gate: completion
- testing_layer: end-to-end
- target_environment: 隔离 env（清 token 与 GH_TOKEN）
- required_evidence: 3 ok / 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/verification/test-evidence/at-003.log
- test_command: python3 docs/system/workspace/scripts/tests/test-credentials-setup.py
- expected_output: SUMMARY: 15 ok, 0 failed
- expected_RED_output: SUMMARY: 0 ok, 12 failed
- actual_RED_output: SUMMARY: 0 ok, 12 failed (develop baseline: missing example/script/doctor)
- actual_output: SUMMARY: 15 ok, 0 failed
- evidence_file: docs/B2-docs/platform/github-credential/raw-20261208T111125Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: passed
- blocker: ""
- task_refs: T3
- case_design: 断言 platform-adapter 含 credentials_doctor 且文案含 URL/权限/脚本入口；detect_reason 接受 token 候选
- red_how: feature — 基线无 doctor 函数，必 RED。

## Unit
- acceptance_target: 凭据探测与文案生成的函数级契约
- testing_layer: unit
- target_environment: test-pre-merge 工位
- required_evidence: unit 1 ok
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/tests/unit/t-credentials-setup-01.sh

## Integration
- acceptance_target: 无凭据场景输出可操作 BLOCKING 且 fail-closed
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: AT-001..AT-003 全绿
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-credentials-setup.py

## End-to-End
- acceptance_target: 用户照 example 与脚本配置后即可使用平台 API
- testing_layer: end-to-end
- target_environment: 临时 credentials.env
- required_evidence: 脚本 --check 路径解析正确
- blocker_taxonomy: execution_pending_or_failed
1. bash docs/system/workspace/scripts/runtime/credentials-setup.sh --check

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 在 test-pre-merge 工位执行 test-credentials-setup.py 与 unit 入口全绿，证据绑定 HEAD。
