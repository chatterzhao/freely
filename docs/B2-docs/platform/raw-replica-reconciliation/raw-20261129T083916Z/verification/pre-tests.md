# Pre-Tests: strict raw close 的阶段感知原因与可重试认证
- issue_id: I-20261129T083916Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: adapter 层在单平台失败时返回 partial（退出码 3），本地不动；翻转失败平台为成功后重跑同一调用得两平台 closed 且退出码 0；fake handler 收到的 close_reason 与相位一致（dropped→`not planned`、absorbed→`completed`）；不可读 truth 判 `error` 而非 `absent`
- acceptance_target: 目标 1 / 目标 2 / 目标 3
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 4 组断言全绿（partial=3、retry=0、reason 透传、不可读≠absent）
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-1.log
- test_command: python3 docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py
- expected_output: "SUMMARY: <n> ok, 0 failed（含 partial=3 / retry=0 / reason forwarded / unreadable!=absent）"
- expected_RED_output: "FAIL close-local-id forwards reason（argv 仍为 completed）；FAIL partial exit code（无 reason 参数位，CLI 拒绝第 6 个实参）"
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- blocker: execution_pending_or_failed
- red_how: 基线 `close-local-id` 把 reason 硬编码为 `completed` 且只读到 `a[4]=kind`，因此「reason 透传」与「partial 退出码」两条断言在基线上必然失败：前者拿到 `completed`，后者会因第 6 个位置实参被忽略而仍按 kind 解析。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-2
- id: AT-002
- requirement: effect 层按相位选原因并通过 argv 传给 adapter；rc=3 时 `platform_state` 保持 `open` 且文件逐字不变；rc=0（两平台 closed）时写 `platform_state=closed` 且 `phase_state`/`completed_at`/`closeout_note` 保留
- acceptance_target: 目标 1 / 目标 3
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 临时 dropped issue.md 三态断言（rc3 不变 / rc0 认证 / argv reason）+ absorbed 相位对照
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-2.log
- test_command: python3 docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py
- expected_output: "SUMMARY: <n> ok, 0 failed（含 rc3 untouched / rc0 certified / argv carries not planned）"
- expected_RED_output: "FAIL effect passes phase reason（argv 无 'not planned'）；FAIL unknown phase fails before platform write（基线无映射函数，AttributeError）"
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- blocker: execution_pending_or_failed
- red_how: 基线 `close_platforms()` 调 adapter 的 argv 固定为 `[... close-local-id local_id json "raw"]`，不含原因；且无相位→原因映射函数，`_close_reason_for` 导入即 AttributeError。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-3
- id: AT-003
- requirement: CLI/脚本实参顺序符合 `close-local-id <local_id> <json> [kind] [reason]`；`cmd-close.sh:157` 把 kind 放在第 4 位、`completed` 放在第 5 位；未知 reason 被 CLI 拒绝且不触达 handler
- acceptance_target: 目标 4
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: 结构断言 4 条（adapter 读取 kind/reason 位、cmd-close 实参顺序、无效 reason 非零退出、kind ≠ completed）
- evidence_level: mock
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-3.log
- test_command: python3 docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py
- expected_output: "SUMMARY: <n> ok, 0 failed（含 kind slot / unsupported reason rejected）"
- expected_RED_output: "FAIL cmd-close kind slot（基线为 \"completed\" \"$kind\"）；FAIL unsupported reason rejected（基线无白名单）"
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- blocker: execution_pending_or_failed
- red_how: 基线 `cmd-close.sh:157` 字面量即为 `"completed" "$kind"`，白名单不存在，两条断言直接可判失败。
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-4
- id: AT-004
- requirement: 三条 dropped raw（raw-20260725T072209Z / raw-20260807T120649Z / raw-20261103T063348Z）在 GitHub 与 Gitee 全部关闭；GitHub 侧 `state_reason=not planned`；本地 `platform_state=closed` 且 `phase_state=dropped`、`completed_at`/`closeout_note` 保留；fresh task-source-scan 对三条 key 不再产生 `platform_close`/`state_mismatch`
- acceptance_target: 目标 5
- testing_layer: end-to-end
- target_environment: fix-raw-20261129T083916Z-close-dropped-platform-replicas（真实双平台）
- required_evidence: 每条 raw 的关闭回执（逐平台状态）+ adapter 读路径复核的 GitHub state_reason + 本地 issue.md 三个字段 + fresh scan JSON 片段
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/verification/test-evidence/acceptance-4.log
- test_command: ./bin/freely issue-sync close raw-20260725T072209Z && ./bin/freely issue-sync close raw-20260807T120649Z && ./bin/freely issue-sync close raw-20261103T063348Z && ./bin/freely task-source-scan --json
- expected_output: 三条命令 rc=0 且逐平台 `closed`；本地 `platform_state: closed`；fresh scan 对三条 key 无 `platform_close`/`state_mismatch` 条目
- expected_RED_output: 基线执行同命令时 GitHub 侧 `state_reason=completed`（原因硬编码），且若不先修 reason 则即使关闭也留下错误语义——RED 证据取「关闭后 GitHub state_reason=completed」的实测记录
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段执行后填写)
- evidence_file: (执行后填写)
- red-green-status: pending
- status: pending
- blocker: execution_pending_or_failed
- red_how: fix 类。RED 时先对其中一条 raw 执行封装关闭，复核 GitHub `state_reason` 得到 `completed`（与 `close_dropped:1018` 的 `not planned` 冲突），即可证明 bug 存在；随后逐条关闭并重扫。
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- case_design: 覆盖六份真实副本（3 key × 2 平台），断言「关闭原因语义 + 本地认证 + scan 清零」三件套，避免只验证「命令 rc=0」这种可被假成功欺骗的表层结论。

## Unit
- acceptance_target: AT-001 / AT-002 / AT-003
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: `test-close-reason-phase-aware.py` 全绿，含 adapter stub、effect stub、结构断言三组
- blocker_taxonomy: execution_pending_or_failed

## Integration
- acceptance_target: AT-004
- testing_layer: end-to-end
- target_environment: fix-raw-20261129T083916Z-close-dropped-platform-replicas
- required_evidence: 六份副本关闭回执 + GitHub state_reason + fresh scan
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
- acceptance_target: AT-004
- testing_layer: end-to-end
- target_environment: fix-raw-20261129T083916Z-close-dropped-platform-replicas → develop merge chain
- required_evidence: guarded 关闭回执 + fresh scan 清零 + PR 门禁回执
- blocker_taxonomy: execution_pending_or_failed
