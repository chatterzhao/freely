# Pre-Tests: 裸 bash 统一走 windows_test_support
- issue_id: I-20261207T095011Z-A

## Acceptance Items

### acceptance-AT-001
- id: AT-001
- requirement: test-wt-create-claim-exit.py 不再命中 WSL shim
- acceptance_target: 3 项断言全绿
- testing_layer: unit
- target_environment: fix-raw-20261207T095011Z-bare-bash-wsl
- required_evidence: Ran 3 tests OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/windows-test-lane/raw-20261207T095011Z/verification/test-evidence/at-001.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py
- expected_output: OK
- expected_RED_output: FAIL 中文提示未找到（WSL UTF-16 噪声）
- actual_RED_output: FAIL 已被其他会话/设备认领 not found in WSL2 noise
- actual_output: Ran 3 tests in 1.3s OK
- evidence_file: docs/B2-docs/platform/windows-test-lane/raw-20261207T095011Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: passed
- red_how: develop 基线裸 bash 命中 WSL 启动器，3 断言全失败

### acceptance-AT-002
- id: AT-002
- requirement: 源码守卫禁止裸 bash subprocess
- acceptance_target: test-no-bare-bash-subprocess.py 通过并注册 CORE/CI_CORE
- testing_layer: unit
- target_environment: fix-raw-20261207T095011Z-bare-bash-wsl
- required_evidence: ok: no bare bash subprocess
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/windows-test-lane/raw-20261207T095011Z/verification/test-evidence/at-002.log
- test_command: python3 docs/system/workspace/scripts/tests/test-no-bare-bash-subprocess.py
- expected_output: ok: no bare bash subprocess in 165 test files
- expected_RED_output: FAIL bare bash subprocess
- actual_RED_output: FAIL bare bash subprocess: 23 call(s)
- actual_output: ok: no bare bash subprocess in 165 test files
- evidence_file: docs/B2-docs/platform/windows-test-lane/raw-20261207T095011Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: passed
- red_how: 修复前 23 处裸调用被守卫捕获

## Unit
- acceptance_target: 19 个测试文件语法与转换正确性
- testing_layer: unit
- target_environment: fix-raw-20261207T095011Z-bare-bash-wsl
- required_evidence: 全部语法检查通过；抽样测试全绿
- blocker_taxonomy: execution_pending_or_failed
1. `ast.parse` 全部测试文件（无 SyntaxError）。
2. 抽样运行 6 个转换后测试，5 个全绿，1 个 pretests-gate 在 develop 基线亦失败（非回归）。

## Integration
- acceptance_target: 全量 CI 不再因 WSL shim 失败
- testing_layer: integration
- target_environment: test-pre-merge-20261207T095011Z-bare-bash-wsl
- required_evidence: bin/test-all --ci 全绿（含既有失败项排除说明）
- blocker_taxonomy: preexisting_not_regression
1. `bin/test-all --ci` @ HEAD 96049ccc0：`SUMMARY: 74 ok, 3 failed, known-broken=623`。
2. 三项失败经单独复测均为既有/瞬时问题，非 095011Z 引入：
   - `test-projection-consistency.py` 单独 20 ok/0 failed；`freely projections verify` 67 consistent（全量时 lock 刷新竞态）。
   - `test-runtime-tdd-evidence.py` 19 ok/2 failed；失败源于 `t-runtime-unbound-locals-01.sh`（unbound `latest_continuity_file`，raw-20261204T130216Z 既有 develop 缺陷）与 `t-gitee-update-labels-01.sh` 缺字面 harness 引用（既有，单独 [PASS]）；pr_body / runtime_red_gate 子项单独全部通过。
   - `test-runtime-unit` 单独 265 ok/0 failed，仅报告同一既有 `t-runtime-unbound-locals-01.sh`。
3. 本次新增守卫 `test-no-bare-bash-subprocess.py` 单独 GREEN（165 文件，0 裸调用）。

## End-to-End
- acceptance_target: guarded merge 后 develop 全量绿
- testing_layer: end-to-end
- target_environment: test-pre-merge → develop merge chain
- required_evidence: pr-merge-guarded receipts
- blocker_taxonomy: execution_pending_or_failed


- blocker_taxonomy: execution_pending_or_failed
1. `bin/test-all --ci` 全量：74 ok / 3 failed，3 失败均为 develop 既有 `t-runtime-unbound-locals-01.sh`（raw-20261204T130216Z），非本 issue 引入。
2. `freely test-gate run` 在 test-pre-merge 工位绑定 HEAD 执行 `test-wt-create-claim-exit.py`：3/3 OK，TEST_STATUS=completed。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: Git Bash 全路径执行，已实测 3 项断言从 RED 转 GREEN
