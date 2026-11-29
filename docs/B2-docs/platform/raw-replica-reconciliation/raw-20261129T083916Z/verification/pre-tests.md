# Pre-Tests: strict raw close 的阶段感知原因与可重试认证
- issue_id: I-20261129T083916Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: adapter 层在单平台失败时返回 partial（退出码 3），本地不动；翻转失败平台为成功后重跑同一调用得两平台 closed 且退出码 0；fake handler 收到的 close_reason 与相位一致（dropped→`not planned`、absorbed→`completed`）；不可读 truth 判 `error` 而非 `absent`
- acceptance_target: 目标 1 / 目标 2 / 目标 3
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 5 组断言全绿（partial=3、retry=0、dropped reason、absorbed reason、不可读≠absent）
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-1-2-3-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py
- expected_output: "SUMMARY: 27 ok, 0 failed"
- expected_RED_output: "FAIL close-local-id forwards reason（argv 仍为 completed）；FAIL adapter validates the reason（无白名单）"
- actual_RED_output: "SUMMARY: 20 ok, 7 failed — 见 test-evidence/acceptance-1-2-3-RED.log（adapter 层 reason 断言在基线即红）"
- actual_output: "SUMMARY: 27 ok, 0 failed（ok adapter module loads / partial outcome exits 3 / retry outcome exits 0 / dropped reason reaches the handler / absorbed reason stays completed / unreadable platform is error, never absent）"
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-1-2-3-GREEN.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 基线 `close-local-id` 把 reason 硬编码为 `completed`，且 `_close_reason_arg` 不存在；stub `_handler_for`/`find_open_replicas_by_local_id` 后仍能观察到 handler 收到 `completed`，故 reason 断言在基线必红。partial/retry 的退出码断言在基线依赖 `_close_local_id_exit_code`，本身已存在，故 AT-001 的 RED 主要由 reason 两条构成。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-2
- id: AT-002
- requirement: effect 层按相位选原因并通过 argv 传给 adapter；rc=3 时 `platform_state` 保持 `open` 且文件逐字不变；rc=0（两平台 closed）时写 `platform_state=closed` 且 `phase_state`/`completed_at`/`closeout_note` 保留；非终态相位在平台写之前失败
- acceptance_target: 目标 1 / 目标 3
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 临时 dropped issue.md 三态断言（rc3 不变 / rc0 认证 / argv reason）+ absorbed 对照 + 非终态零平台调用
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-1-2-3-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py
- expected_output: "SUMMARY: 27 ok, 0 failed"
- expected_RED_output: "FAIL dropped close argv carries the phase reason — argv 尾部为 ['raw']（无 reason）"
- actual_RED_output: "FAIL dropped close argv carries the phase reason — ['…', 'raw']；FAIL dropped close argv keeps kind before reason；FAIL absorbed close argv carries completed（见 acceptance-1-2-3-RED.log）"
- actual_output: "ok dropped close argv carries the phase reason / ok dropped close argv keeps kind before reason / ok partial close returns 3 / ok partial close leaves the metadata untouched / ok retried close returns 0 / ok retried close certifies platform_state=closed / ok dropped phase survives certification / ok dropped closeout note survives certification / ok absorbed close argv carries completed / ok non-terminal phase never reaches the platform"
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-1-2-3-GREEN.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 基线 `close_platforms()` 的 argv 固定为 `[... close-local-id local_id json "raw"]`，不含原因；`_close_reason_for` 也不存在。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-3
- id: AT-003
- requirement: CLI/脚本实参顺序符合 `close-local-id <local_id> <json> [kind] [reason]`；`cmd-close.sh:157` 把 kind 放在第 4 位、`completed` 放在第 5 位；未知 reason 被 CLI 拒绝且不触达 handler/平台
- acceptance_target: 目标 4
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 结构断言 + 无效 reason 非零退出
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-1-2-3-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py
- expected_output: "SUMMARY: 27 ok, 0 failed"
- expected_RED_output: "FAIL close-local-id reads reason from slot 5；FAIL cmd-close passes kind then reason；FAIL unsupported reason is rejected"
- actual_RED_output: "FAIL close-local-id reads reason from slot 5 — 基线 CLI 只读到 a[4]；FAIL cmd-close passes kind then reason — 基线为 \"completed\" \"$kind\"；FAIL unsupported reason is rejected — rc=0（见 acceptance-1-2-3-RED.log）"
- actual_output: "ok close-local-id reads kind from slot 4 / ok close-local-id reads reason from slot 5 / ok adapter validates the reason / ok cmd-close passes kind then reason / ok unsupported reason is rejected before any platform read"
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-1-2-3-GREEN.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: 基线 `cmd-close.sh:157` 字面量为 `"completed" "$kind"`，adapter 无 `_close_reason_arg`，探测命令（不存在的 local id，零平台写）返回 rc=0。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-4
- id: AT-004
- requirement: 三条 raw 的六份副本实测 CLOSED；`freely issue-sync close` 逐条 rc=0 并把本地 `platform_state` 认证为 `closed`；`phase_state=dropped`、`completed_at`、`closeout_note` 保留；fresh `task-source-scan` 对三条 key 零 `platform_close`/`state_mismatch`。**不**断言回改历史已关闭副本的 GitHub `state_reason`（实测不可改）；三条 raw 的 `platform_state` 文档镜像按 B1 §0.5 由独立 governance-only lane 落地，本 PR 仅保留实测证据
- acceptance_target: 目标 5
- testing_layer: end-to-end
- target_environment: fix-raw-20261129T083916Z-close-dropped-platform-replicas（真实双平台）
- required_evidence: 三条关闭回执（逐平台 closed）+ 本地三个字段 + 六份副本 CLOSED 的只读复核 + fresh scan 清零
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-4.log
- test_command: ./bin/freely issue-sync close raw-20260725T072209Z && ./bin/freely issue-sync close raw-20260807T120649Z && ./bin/freely issue-sync close raw-20261103T063348Z && ./bin/freely task-source-scan --json
- expected_output: 三条 rc=0，逐平台 `closed`；本地 `platform_state: closed`；六份副本 CLOSED；fresh scan 对三条 key 0 条 mismatch、0 条 platform_sync_batch
- expected_RED_output: RED 证据是「本地 `platform_state: open` 而平台副本已 CLOSED」的失配记录（`task-source-scan` 报 `terminal phase=dropped but platform_state=open`，`2a_state_mismatch`），以及严格关闭链路上 reason 被硬编码为 `completed` 的 argv 证据（见 AT-002 的 RED 输出）
- actual_RED_output: "scan 对三条 key 各报 1 条 2a_state_mismatch（platform_state=open）；effect argv 尾部为 ['raw'] 无 reason（acceptance-1-2-3-RED.log）"
- actual_output: "三条 close rc=0（github closed / gitee closed）；本地 platform_state=closed 且 phase_state=dropped、completed_at/closeout_note 保留；adapter fetch 复核六份副本均 CLOSED；fresh scan: mismatch_items_for_target_keys=0, platform_sync_batch_items=0"
- evidence_file: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-4.log
- red-green-status: green
- status: passed
- blocker: execution_pending_or_failed
- red_how: fix 类。RED 时 `task-source-scan --json` 对三个 key 各返回一条 `2a_state_mismatch`（缓存 open vs 相位 dropped），且 effect 层 argv 无 reason；GREEN 后封装 close 认证缓存、argv 带 `not planned`。
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- case_design: 覆盖六份真实副本（3 key × 2 平台）的实测状态 + 本地认证 + scan 清零三件套；平台原因语义无法在「已关闭副本」上验证，故由 AT-001/002/003 的 argv/handler 断言承担，避免用不可观察的事实充数。

## Unit
- acceptance_target: AT-001 / AT-002 / AT-003
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: `test-close-reason-phase-aware.py` 全绿（adapter stub / effect stub / 结构断言三组，27 项）
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py` — AT-001：stub `configured_platforms` / `find_open_replicas_by_local_id` / `_handler_for`，断言 partial=3、retry=0、dropped/absorbed reason 到达 handler、不可读 truth 判 error。
2. 同一脚本 — AT-002：stub `subprocess.run`，对临时 dropped issue.md 断言 rc3 文件不变、rc0 认证 closed、argv 带 `not planned`/`raw`，absorbed 对照 `completed`，非终态零平台调用。
3. 同一脚本 — AT-003：断言 `close-local-id` 读 `a[4]`(kind)/`a[5]`(reason)、`cmd-close.sh` 实参为 `"$kind" "completed"`、未知 reason 非零退出。

## Integration
- acceptance_target: AT-004
- testing_layer: end-to-end
- target_environment: fix-raw-20261129T083916Z-close-dropped-platform-replicas
- required_evidence: 六份副本 CLOSED 复核 + 三条关闭回执 + fresh scan 清零
- blocker_taxonomy: execution_pending_or_failed
1. `./bin/freely issue-sync close raw-<key>` × 3 — 逐条回执 github/gitee 均 `closed`，rc=0。
2. `python3 docs/system/workspace/scripts/sync/platform-adapter.py fetch <platform> <issue_id>` × 6 — 只读复核六份副本 `state=CLOSED`。
3. `./bin/freely task-source-scan --json` — 对三条 key 断言 `mismatch_items_for_target_keys=0` 且 `platform_sync_batch_items=0`。

## End-to-End
- acceptance_target: AT-004
- testing_layer: end-to-end
- target_environment: fix-raw-20261129T083916Z-close-dropped-platform-replicas → develop merge chain
- required_evidence: 封装关闭回执 + fresh scan 清零 + PR 门禁回执
- blocker_taxonomy: execution_pending_or_failed
1. `freely wt-close`/`pr-merge-guarded` 收口时，`freely_wt_assert_raw_reconciled_readonly` 对本 lane 的 raw 通过（副本与本地认证一致）。
2. direct evidence：`verification/test-evidence/acceptance-4.log` 的三段（close 回执 / fetch 复核 / fresh scan）在同一批次采集。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 三条 dropped raw 在本工位对真实 GitHub + Gitee 执行封装关闭并通过认证（rc=0 × 3，platform_state=closed，六份副本 fetch 复核 CLOSED，fresh scan 0 mismatch）。历史已关闭副本的 GitHub state_reason 不可回改，已在 B1 §0.4 记录为既成事实，不计入本项判定。
