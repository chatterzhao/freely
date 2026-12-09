# Pre-Tests: daemon stop 候选 pid 变量 set -u 安全初始化
- issue_id: I-20261207T034257Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 在无任何 pid 文件的已初始化临时项目上执行 `daemon stop`，不再出现 `unbound variable`（覆盖候选 pid 变量与 `AGENT_AI_TOOL`）
- acceptance_target: candidate 验收 2（无 pid 文件时 stop 不崩溃）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T034257Z-daemon-stop-candidate-unbound
- required_evidence: `test-daemon-stop-candidates-unbound.sh` 输出 `OK: daemon stop exited without unbound variable`
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-daemon-stop-candidates-unbound.sh
- test_command: bash docs/system/workspace/scripts/tests/test-daemon-stop-candidates-unbound.sh
- expected_output: OK: daemon stop exited without unbound variable
- expected_RED_output: FAIL: daemon stop hit unbound variable（含 `line ...: watchdog_candidates: unbound variable` 或 `AGENT_AI_TOOL: unbound variable`）
- actual_RED_output: FAIL: daemon stop hit unbound variable / line 22281: watchdog_candidates: unbound variable（rc=1，见 at-001-red.log）
- actual_output: OK: daemon stop exited without unbound variable（rc=0，见 at-001-green.log）
- evidence_file: docs/B2-docs/runtime/daemon/raw-20261207T034257Z/verification/test-evidence/at-001-green.log
- red-green-status: green
- status: passed
- blocker:
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: T1,T2
- case_design: 构造已初始化临时项目（copy `.freely/config.toml`），调用真实 `docs/system/workspace/scripts/runtime/freely daemon stop --project <tmp>`；断言 stdout+stderr 不含 `unbound variable`，脚本据此输出 OK/FAIL。
- red_how: 未修复代码上，无 pid 文件路径触发 `watchdog_candidates: unbound variable`，测试输出 FAIL（已实测复现 line 22281）。

## Unit
- acceptance_target: `stop_project_runtime` 局部候选变量在 set -u 下已初始化
- testing_layer: unit
- target_environment: feature worktree（fix/raw-20261207T034257Z-daemon-stop-candidate-unbound）
- required_evidence: 源码声明包含 `watchdog_candidates=""`、`dispatcher_candidates=""`、`supervisor_candidates=""`
- blocker_taxonomy: execution_pending_or_failed
- not_applicable_reason: covered_by_more_realistic_required_surface
- not_applicable_explanation: 该函数无独立可调用的单元边界（位于 20K 行 runtime 单体脚本内），单独抽函数做单测会引入非产品代码；以真实入口端到端回归覆盖更贴近故障面。
- replacement_evidence: AT-001 在真实 `freely daemon stop` 入口上执行，直接覆盖未初始化变量的崩溃路径。

## Integration
- acceptance_target: 真实命令入口（bin/runtime 转发链）在无进程时 stop 正常
- testing_layer: integration
- target_environment: test-pre-merge-20261207T034257Z-daemon-stop-candidate-unbound
- required_evidence: AT-001 `OK: daemon stop exited without unbound variable`
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位运行 `bash docs/system/workspace/scripts/tests/test-daemon-stop-candidates-unbound.sh`。

## End-to-End
- acceptance_target: 端到端确认修复后不再出现 unbound
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261207T034257Z-daemon-stop-candidate-unbound → develop merge chain
- required_evidence: AT-001 全绿 + 合并 receipt
- blocker_taxonomy: execution_pending_or_failed
1. 运行 AT-001 回归脚本并对结果判定 GREEN。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 回归脚本直接调用真实 runtime 脚本 `docs/system/workspace/scripts/runtime/freely` 的真实 `daemon stop` 分支，非 mock；仅用临时已初始化项目隔离 pid 目录，不依赖预置进程。
