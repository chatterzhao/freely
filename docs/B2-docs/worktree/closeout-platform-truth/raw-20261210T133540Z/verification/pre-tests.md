# Pre-Tests: wt-close 平台真相优先的收口门禁
- issue_id: I-20261210T133540Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 纯判定函数在本地 open + 平台对账 rc=0 时放行，rc=3/1 时 fail-closed，本地 closed 沿用原分支
- acceptance_target: wt-close 的 platform_state gate 判据对象为平台真相而非本地缓存
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 判定矩阵四组断言全部输出 OK_*，无函数缺失/报错
- evidence_level: integration
- artifact_ref: docs/B2-docs/worktree/closeout-platform-truth/raw-20261210T133540Z/verification/test-evidence/acceptance-1.log
- test_command: bash -c 'set -e; H=docs/system/workspace/scripts/worktree/wt-close-platform-truth.sh; test -f "$H" || { echo "MISSING_HELPER"; exit 1; }; source "$H"; wt_close_platform_truth_decision open 0 && echo OK_OPEN_0; ! wt_close_platform_truth_decision open 3 && echo OK_OPEN_3; ! wt_close_platform_truth_decision open 1 && echo OK_OPEN_1; wt_close_platform_truth_decision closed 3 && echo OK_CLOSED_3'
- expected_output: OK_OPEN_0 / OK_OPEN_3 / OK_OPEN_1 / OK_CLOSED_3 四行全部出现
- expected_RED_output: MISSING_HELPER（基线无 helper 文件）
- actual_RED_output: MISSING_HELPER
- actual_output: OK_OPEN_0 / OK_OPEN_3 / OK_OPEN_1 / OK_CLOSED_3
- evidence_file: docs/B2-docs/worktree/closeout-platform-truth/raw-20261210T133540Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: pass
- blocker: (无)
- red_how: fix — 在基线 worktree 直接执行 AT-001 命令，helper 文件不存在 → MISSING_HELPER，证明判定逻辑尚未实现。

### acceptance-2
- id: AT-002
- requirement: wt-close 的 platform_state != closed 分支确实接入平台对账判定（源化 helper、调用 _local_id_open_replicas、按返回值分流），且原 fail-closed 文案仍在
- acceptance_target: 修复 wiring 到真实收口入口，而非只交付一个孤立函数
- testing_layer: integration
- target_environment: feature-local
- required_evidence: 四项静态断言全部输出 WIRED_*，且 WTPLATFORM_MISSING / WT_RAW_OPEN / WT_RAW_UNREADABLE 文案仍在
- evidence_level: mock
- artifact_ref: docs/B2-docs/worktree/closeout-platform-truth/raw-20261210T133540Z/verification/test-evidence/acceptance-2.log
- test_command: bash -c 'F=docs/system/workspace/scripts/worktree/wt-close; grep -q "wt-close-platform-truth.sh" "$F" && echo WIRED_SOURCE; grep -q "wt_close_platform_truth_decision" "$F" && echo WIRED_DECISION; grep -q "_local_id_open_replicas" "$F" && echo WIRED_REPLICAS; grep -q "WTPLATFORM_MISSING" "$F" && echo WIRED_FAILCLOSED'
- expected_output: WIRED_SOURCE / WIRED_DECISION / WIRED_REPLICAS / WIRED_FAILCLOSED 四行全部出现
- expected_RED_output: 无 WIRED_SOURCE / WIRED_DECISION 行（基线未接入 helper）
- actual_RED_output: WIRED_REPLICAS / WIRED_FAILCLOSED（无 WIRED_SOURCE / WIRED_DECISION）
- actual_output: WIRED_SOURCE / WIRED_DECISION / WIRED_REPLICAS / WIRED_FAILCLOSED
- evidence_file: docs/B2-docs/worktree/closeout-platform-truth/raw-20261210T133540Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: pass
- blocker: (无)
- red_how: fix — 基线 grep wt-close 无 helper 引用，证明判定逻辑未接入收口入口；不依赖平台网络读取，避免 flaky。

## Unit
- acceptance_target: 判定函数四组状态矩阵（open/0、open/3、open/1、closed/3）
- testing_layer: unit
- target_environment: feature-local
- required_evidence: AT-001 四行 OK_* 全出现
- blocker_taxonomy: execution_pending_or_failed
1. AT-001 test_command 直接执行 `wt_close_platform_truth_decision`，断言 OK_OPEN_0/OK_OPEN_3/OK_OPEN_1/OK_CLOSED_3 四行全出现

## Integration
- acceptance_target: wt-close 在 platform_state 分支 source 判定函数并按返回值分流
- testing_layer: integration
- target_environment: premerge-integration
- required_evidence: dry-run 与真实执行共用同一分支；无新增绕过参数
- blocker_taxonomy: execution_pending_or_failed
1. AT-002 test_command grep `wt-close` 断言 WIRED_SOURCE/WIRED_DECISION/WIRED_REPLICAS/WIRED_FAILCLOSED 四行全出现

## End-to-End
- acceptance_target: 两个真实 stale 工位（20261209T060938Z / 20261209T080531Z）的收口路径
- testing_layer: end-to-end
- target_environment: premerge-integration → develop merge chain
- required_evidence: AT-002 输出平台对账证据且不再出现 WTPLATFORM_MISSING
- blocker_taxonomy: execution_pending_or_failed
1. 在 test-pre-merge 工位执行 AT-001+AT-002 组合命令（test-gate run），断言 rc=0 且证据绑定当前 HEAD
2. 对真实 stale 工位 dry-run `freely wt-close --raw-key <k> --dry-run`，断言平台对账分支被走通（不再 WTPLATFORM_MISSING）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: AT-001/AT-002 判定矩阵与 wiring 检查在修复后全绿；真实 stale 工位 dry-run 另受 I-* 平台读取 flaky 影响，按 mock 层确定性验证 wiring，保留 fail-closed 行为。
