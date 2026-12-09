# Pre-Tests: doing 认领按 session 判归属

- issue_id: I-20261209T060938Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 同 session（local.session == current.session，含双方空）→ release 摘牌放行；无本地记录 → block；异 session → block
- acceptance_target: raw-20261209T060938Z「同 session 放行 / 无记录或异 session 阻塞」
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: `test-doing-release-session-gate.py` mine/no-record/foreign 断言 PASS + 更新后 `test-wt-create-doing-claim.py` 全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/AT-001-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-release-session-gate.py
- expected_output: rc=0；SUMMARY: N ok, 0 failed
- expected_RED_output: rc!=0；mine 仍释放但 no-record/foreign 未阻塞（旧 release 无条件摘牌）
- actual_RED_output: 'rc=1；4 failures + 2 errors（no_record/foreign 未阻塞、human_authorized 无该参数）'
- actual_output: 'rc=0；6/6 OK（mine 放行 / no-record block / foreign block / empty+empty mine）'
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/AT-001-GREEN.log
- red-green-status: green
- status: passed
- red_how: 新增 session-gate 测试后，在未改的 release_doing（无条件摘牌）上跑 → no-record/foreign 用例未阻塞，测试 FAIL。

### acceptance-2
- id: AT-002
- requirement: `--human-authorized --reason` → 原子 takeover（from→to 审计、保留 doing 标签、不删对方记录）；缺 `--reason` → block
- acceptance_target: raw-20261209T060938Z「人类授权接管」
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: `test-doing-release-session-gate.py` takeover / reason-required 断言 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/AT-002-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-doing-release-session-gate.py
- expected_output: rc=0；takeover 断言含 from_session/to_session/reason
- expected_RED_output: rc!=0；release_doing 无 human_authorized 参数（TypeError）或无 takeover 语义
- actual_RED_output: 'rc=1；release_doing 无 human_authorized 参数 → TypeError / 无 takeover 语义'
- actual_output: 'rc=0；takeover 记录 from→to+reason、保留 doing 标签、缺 reason 阻塞'
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/AT-002-GREEN.log
- red-green-status: green
- status: passed
- red_how: 未实现时 release_doing 无 human_authorized/takeover，测试 FAIL。

### acceptance-3
- id: AT-003
- requirement: 既有 doing/claim 测试不回归（含更新后的 test_release_removes_doing）
- acceptance_target: raw-20261209T060938Z「不破既有契约」
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: `bin/test-all` 中 doing/claim 相关测试全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/AT-003-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-create-doing-claim.py && python3 docs/system/workspace/scripts/tests/test-claim-lease-ttl.py && python3 docs/system/workspace/scripts/tests/test-doing-status-readonly.py && python3 docs/system/workspace/scripts/tests/test-wt-claim-decision-exit-code.py
- expected_output: rc=0（4 项全绿）
- expected_RED_output: rc!=0（release 新门导致旧 test_release 契约失败）
- actual_RED_output: 'rc!=0；旧 test_release（无本地记录直接 release）在新门下降 block'
- actual_output: 'rc=0；4 项（doing-claim/lease/readonly/decision）全绿'
- evidence_file: docs/B2-docs/platform/doing-claim-lifecycle/raw-20261209T060938Z/verification/test-evidence/AT-003-GREEN.log
- red-green-status: green
- status: passed
- red_how: 更新测试前跑旧 test_release（无本地记录直接 release），在新实现下会 block。

## Unit
- acceptance_target: release_doing 归属门 + takeover 单函数行为
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: test-doing-release-session-gate.py 全绿
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-doing-release-session-gate.py`

## Integration
- acceptance_target: 既有 doing/claim/lease/readonly/decision 测试不破
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: AT-003 4 项全绿
- blocker_taxonomy: execution_pending_or_failed
1. `python3 ...test-wt-create-doing-claim.py ...test-claim-lease-ttl.py ...test-doing-status-readonly.py ...test-wt-claim-decision-exit-code.py`

## End-to-End
- acceptance_target: release-doing CLI 分派解析新 flags，含 rc 契约
- testing_layer: end_to_end
- target_environment: test-pre-merge 工位
- required_evidence: 真实 `platform-adapter.py release-doing --help 语义` 通过 `--human-authorized --reason` 参数解析
- blocker_taxonomy: execution_pending_or_failed
1. `FREELY_PROJECT_ROOT=<tmp> python3 .../platform-adapter.py release-doing <key> --human-authorized --reason "接管"`（无凭证时读失败 → debt/unknown 不伪造）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 归属判定为纯本地记录 + session 环境变量判据，测试用临时 FREELY_PROJECT_ROOT 目录隔离真实 doing-claims，无 mock；平台写路径由既有 FakeHandler 覆盖。