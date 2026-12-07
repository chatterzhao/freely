# Pre-Tests: unit 缓存环境指纹
- issue_id: I-20261205T103841Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: 指纹包含 python3 解释器与 PATH
- acceptance_target: run_cached.sh `_fingerprint` 引用 sys.executable 与 PATH
- testing_layer: unit
- target_environment: test-pre-merge-20261205T103841Z-unit-cache-env-fingerprint
- required_evidence: 源码静态断言通过
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/unit-cache-env-fingerprint/raw-20261205T103841Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-unit-cache-env-fingerprint.py at-001
- expected_output: PASS at-001: fingerprint includes interpreter and PATH
- expected_RED_output: FAIL at-001: fingerprint lacks interpreter/PATH
- actual_RED_output: FAIL at-001: fingerprint lacks interpreter/PATH
- actual_output: PASS at-001: fingerprint includes interpreter and PATH
- evidence_file: docs/B2-docs/runtime/unit-cache-env-fingerprint/raw-20261205T103841Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: 修复前指纹无 sys.executable/PATH，静态断言失败

### acceptance-AT-002
- id: AT-002
- requirement: 换 python3 解释器后缓存 miss
- acceptance_target: 两个不同 python3 目录下同语料产生两个不同缓存 key
- testing_layer: integration
- target_environment: test-pre-merge-20261205T103841Z-unit-cache-env-fingerprint
- required_evidence: 缓存目录下出现 >=2 个 key 子目录
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/unit-cache-env-fingerprint/raw-20261205T103841Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-unit-cache-env-fingerprint.py at-002
- expected_output: PASS at-002: interpreter change misses cache (2 keys)
- expected_RED_output: FAIL at-002: same cache key reused across interpreters
- actual_RED_output: FAIL at-002: same cache key reused across interpreters (keys=1)
- actual_output: PASS at-002: interpreter change misses cache (2 keys)
- evidence_file: docs/B2-docs/runtime/unit-cache-env-fingerprint/raw-20261205T103841Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前指纹不含解释器/PATH，两次运行命中同一 KEY，只生成 1 个缓存目录

## Unit
- acceptance_target: 指纹含解释器/PATH
- testing_layer: unit
- target_environment: test-pre-merge-20261205T103841Z-unit-cache-env-fingerprint
- required_evidence: AT-001 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-unit-cache-env-fingerprint.py at-001`，断言指纹引用 sys.executable 与 PATH（AT-001，证据 at-001.log）。

## Integration
- acceptance_target: 换解释器后确实 miss
- testing_layer: integration
- target_environment: test-pre-merge-20261205T103841Z-unit-cache-env-fingerprint
- required_evidence: AT-002 通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 docs/system/workspace/scripts/tests/test-unit-cache-env-fingerprint.py at-002`，临时语料 + 两解释器路径跑两次断言 2 个 key（AT-002，证据 at-002.log）。

## End-to-End
- acceptance_target: 真实 run_cached.sh 入口在环境变化时 miss
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261205T103841Z-unit-cache-env-fingerprint → develop merge chain
- required_evidence: AT-002 通过（真实调用 run_cached.sh）+ guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 由 AT-002 覆盖，真实执行 run_cached.sh 两次，证据 at-002.log。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 bash 执行 run_cached.sh 与真实 python 解释器，无 mock
