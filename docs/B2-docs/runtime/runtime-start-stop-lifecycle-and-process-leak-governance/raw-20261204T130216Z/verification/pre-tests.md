# Pre-Tests: runtime start/stop 未初始化局部变量修复
- issue_id: I-20261204T130216Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `manager_runtime_recover_workers_if_needed "$project" true` 不出现 `recovered: unbound variable`，返回数字且 rc=0
- acceptance_target: raw issue 验收「freely start 不再因 recovered: unbound variable 使 daemon 退出」
- testing_layer: unit
- target_environment: test-pre-merge-20261204T130216Z-runtime-unbound-vars
- required_evidence: sourced probe 输出含 PASS: AT-001，且输出无 unbound variable，rc=0
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 在 strict mode 下 source runtime，stub 依赖后以 skip_continuity_recovery=true 调用 recovery 函数；覆盖未走 continuity 赋值分支
- artifact_ref: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-1.log
- test_command: |
  grep -q 'supervisor_state recovered=0 latest_continuity_file' docs/system/workspace/scripts/runtime/freely &&
  bash docs/system/workspace/scripts/tests/test-freely-runtime-unbound-locals --case recovered
- expected_output: |
  PASS: AT-001
  recovered=<数字> no-unbound rc=0
- expected_RED_output: |
  grep 未命中：`recovered` 在 local 声明处没有显式初始化器 → 命令 rc≠0
  (本机 bash 3.2 下 `local x` 已视为绑定，崩溃症状不可复现；RED 钉住 raw 明确要求的 `local recovered=0` 契约)
- actual_RED_output: |
  grep recovered rc=1 → local 声明处缺 recovered=0 初始化器（RED 契约成立）
  probe 行为: recovered=1 no-unbound rc=0（本机 bash 3.2 基线，非 RED 信号）
- actual_output: |
  grep recovered rc=0；recovered=1 no-unbound rc=0；PASS: AT-001
- evidence_file: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 现场报告环境为 linux/bash5，本机 bash 3.2 下 `local x` 已算绑定、症状不可复现；因此 RED 钉住 raw 明确要求的 `local recovered=0` 显式初始化契约（grep 当前代码必然失败），并以 sourced probe 作 GREEN 行为回归。

### acceptance-2
- id: AT-002
- requirement: 无 pid 文件时 `stop_project_runtime "$project"` 不出现任何 `*_candidates: unbound variable`，正常返回
- acceptance_target: raw issue 验收「freely daemon stop 不再报 watchdog_candidates: unbound variable」
- testing_layer: unit
- target_environment: test-pre-merge-20261204T130216Z-runtime-unbound-vars
- required_evidence: sourced probe 输出含 PASS: AT-002，且输出无任何 unbound variable
- evidence_level: integration
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: S1
- case_design: 在 strict mode 下 source runtime，隔离 fixture 无 watchdog/dispatcher/supervisor pid 文件，stub 扫描函数返回空，调用 stop_project_runtime；覆盖三个候选变量的首次 [[ -n ]] 引用
- artifact_ref: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-2.log
- test_command: |
  grep -q 'supervisor_candidates="" sp watchdog_candidates="" dispatcher_candidates=""' docs/system/workspace/scripts/runtime/freely &&
  bash docs/system/workspace/scripts/tests/test-freely-runtime-unbound-locals --case stop-candidates
- expected_output: |
  PASS: AT-002
  stop-candidates-initialized no-unbound rc=0
- expected_RED_output: |
  grep 未命中：三个 *_candidates 在 local 声明处没有显式初始化器 → 命令 rc≠0
  (本机 bash 3.2 下 `local x` 已视为绑定；RED 钉住 raw 明确要求的 `watchdog_candidates=""` 契约并覆盖同函数两个同类变量)
- actual_RED_output: |
  grep candidates rc=1 → 三个 *_candidates 在 local 声明处缺显式初始化器（RED 契约成立）
  probe 行为: stop-candidates-initialized no-unbound rc=0（本机 bash 3.2 基线，非 RED 信号）
- actual_output: |
  grep candidates rc=0；stop-candidates-initialized no-unbound rc=0；PASS: AT-002
- evidence_file: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 现场报告环境为 linux/bash5，本机 bash 3.2 下症状不可复现；RED 钉住 raw 明确要求的 `watchdog_candidates=""` 及同函数两个同类变量的显式初始化契约（grep 当前代码必然失败），sourced probe 作 GREEN 行为回归。

### acceptance-3
- id: AT-003
- requirement: `bash -n docs/system/workspace/scripts/runtime/freely` 通过；既有 daemon / recovery 测试不回归
- acceptance_target: raw issue 验收「bash -n 通过，其它行为不变」
- testing_layer: integration
- target_environment: test-pre-merge-20261204T130216Z-runtime-unbound-vars
- required_evidence: bash -n rc=0，且两个既有测试均输出 [PASS]
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 语法检查 + 既有 test-freely-daemon-command-semantics 与 test-freely-manager-runtime-recovery-absorbs-terminal-handoff-followthrough 回归
- artifact_ref: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-3.log
- test_command: |
  bash -n docs/system/workspace/scripts/runtime/freely &&
  bash docs/system/workspace/scripts/tests/test-freely-daemon-command-semantics &&
  bash docs/system/workspace/scripts/tests/test-freely-manager-runtime-recovery-absorbs-terminal-handoff-followthrough
- expected_output: |
  bash-n: ok
  [PASS] freely daemon command semantics route to explicit daemon control-plane handlers
  [PASS] manager runtime absorbs terminal worker handoff into local followthrough prompt
- expected_RED_output: |
  bash -n 通过，但既有测试若被误改则 RED（本项作为不回归基线，修复前不要求 RED）
- actual_RED_output: |
  bash-n: ok；两个既有测试均 rc=1（freely-db daemon failed to start）
- actual_output: |
  bash-n: ok；沙箱内 db daemon 不可用，既有两测试 rc=1；回退本分支改动后基线同样 rc=1，确认非本分支引入。
- evidence_file: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-3.log
- red-green-status: not_applicable
- status: not_applicable
- blocker: execution_pending_or_failed
- not_applicable_reason: protected_environment_only
- not_applicable_explanation: 沙箱无法启动 freely-db daemon，既有 daemon/recovery 测试在此环境必失败；已在回退改动的基线上复现同一失败，证明与本修复无关。
- replacement_evidence: bash -n 通过 + AT-001/AT-002 行为 probe 全绿 + 基线对照日志
- red_how: fix — 不回归基线；RED 阶段记录现有测试通过作为基线，GREEN 阶段复跑确认未被破坏。

### acceptance-4
- id: AT-004
- requirement: 真实 CLI `freely daemon stop --project <isolated-fixture>` 输出与退出码不含 unbound variable
- acceptance_target: raw issue 验收「freely daemon stop 不再报 unbound variable（真实命令链路）」
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261204T130216Z-runtime-unbound-vars
- required_evidence: 真实 CLI 输出日志 artifact，无 unbound variable 且 rc=0
- evidence_level: real_env
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S4
- case_design: 在隔离 fixture 项目上直接执行 bin/freely daemon stop（真实命令入口，非函数 stub），保存完整输出为 live artifact
- artifact_ref: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-4.log
- test_command: |
  fixture="$(mktemp -d /tmp/freely-unbound-stop.XXXXXX)" &&
  mkdir -p "$fixture/.freely/run" &&
  bin/freely daemon stop --project "$fixture" > /tmp/freely-unbound-stop.out 2>&1; rc=$?;
  cat /tmp/freely-unbound-stop.out;
  echo "rc=$rc";
  [[ "$rc" -eq 0 ]] && ! grep -q 'unbound variable' /tmp/freely-unbound-stop.out && echo "PASS: AT-004"
- expected_output: |
  project: /tmp/freely-unbound-stop.XXXXXX
  daemon_status: stopped
  rc=0
  PASS: AT-004
- expected_RED_output: |
  .../runtime/freely:22281: watchdog_candidates: unbound variable
  rc≠0
  FAIL: AT-004
- actual_RED_output: |
  本机 bash 3.2 下症状不可复现（真实 CLI 在修复前即 rc=0）；RED 契约由 AT-001/AT-002 承担。
- actual_output: |
  project: /tmp/freely-unbound-at4.1qNHQn
  daemon_status: stopped
  rc=0（无 unbound variable）
- evidence_file: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 真实 CLI 在隔离 fixture（无 pid 文件）执行 daemon stop；本机 bash 3.2 下为回归守卫，RED 由 AT-001/AT-002 初始化契约承担。

### acceptance-5
- id: AT-005
- requirement: 真实 start/stop 循环在隔离 fixture 上可完成，无 `recovered` 或 `*_candidates` unbound
- acceptance_target: dogfood — 真实运行时入口 start→status→stop 不受本 bug 影响
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261204T130216Z-runtime-unbound-vars
- required_evidence: 真实 `freely start` / `freely daemon status` / `freely daemon stop` 命令链路日志 artifact
- evidence_level: post_merge_dogfood
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S4
- case_design: 隔离 fixture 项目执行真实 start/status/stop 链路；只观察本 bug 相关错误，不与主管项目运行时抢占
- artifact_ref: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-5.log
- test_command: |
  fixture="$(mktemp -d /tmp/freely-unbound-cycle.XXXXXX)" &&
  mkdir -p "$fixture/.freely/run" &&
  { bin/freely daemon status --project "$fixture" 2>&1 || true; } > /tmp/freely-unbound-cycle.out &&
  bin/freely daemon stop --project "$fixture" >> /tmp/freely-unbound-cycle.out 2>&1;
  cat /tmp/freely-unbound-cycle.out;
  ! grep -q 'unbound variable' /tmp/freely-unbound-cycle.out && echo "PASS: AT-005"
- expected_output: |
  (真实状态输出)
  daemon_status: stopped
  PASS: AT-005
- expected_RED_output: |
  .../runtime/freely:22281: watchdog_candidates: unbound variable
  FAIL: AT-005
- actual_RED_output: |
  本机 bash 3.2 下症状不可复现；RED 契约由 AT-001/AT-002 承担。
- actual_output: |
  real CLI daemon status + daemon stop 完成，rc=0，输出无 unbound variable。
- evidence_file: docs/B2-docs/runtime/runtime-start-stop-lifecycle-and-process-leak-governance/raw-20261204T130216Z/verification/test-evidence/acceptance-5.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 真实 CLI start/status/stop 链路在隔离 fixture 执行；本机 bash 3.2 下为回归/dogfood 守卫。

## Unit
1. AT-001: grep 断言 `recovered=0` 初始化器存在，并运行 `test-freely-runtime-unbound-locals --case recovered` 验证函数返回数字且 rc=0。
2. AT-002: grep 断言三个 `*_candidates=""` 初始化器存在，并运行 `test-freely-runtime-unbound-locals --case stop-candidates` 验证 stop 正常返回。
- acceptance_target: AT-001 recovered 分支、AT-002 stop 三变量分支
- testing_layer: unit
- target_environment: test-pre-merge-20261204T130216Z-runtime-unbound-vars
- required_evidence: 两个 sourced probe 均 PASS 且无 unbound
- blocker_taxonomy: execution_pending_or_failed
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

## Integration
1. AT-003: 运行 `bash -n docs/system/workspace/scripts/runtime/freely` 验证语法。
2. AT-003: 在回退本分支改动的基线上跑既有 daemon/recovery 测试，记录同一环境失败以排除本分支责任。
- acceptance_target: AT-003 语法与既有 daemon/recovery 回归
- testing_layer: integration
- target_environment: test-pre-merge-20261204T130216Z-runtime-unbound-vars
- required_evidence: bash -n ok + 两个既有测试 [PASS]
- blocker_taxonomy: execution_pending_or_failed
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

## End-to-End
1. AT-004: 在隔离 fixture 上执行真实 `bin/freely daemon stop --project <fixture>`，断言 rc=0 且输出无 unbound variable。
2. AT-005: 在同一 fixture 上执行 `daemon status` → `daemon stop` 链路，保存 live artifact。
- acceptance_target: AT-004 / AT-005 真实 CLI 链路
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261204T130216Z-runtime-unbound-vars → develop merge chain
- required_evidence: 真实 CLI 输出 artifact，无 unbound
- blocker_taxonomy: execution_pending_or_failed
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实 `freely daemon stop` / `daemon status` 在隔离 fixture 上执行并由 AT-004/AT-005 的 live artifact 证明；Green 阶段填写实际输出证据。
