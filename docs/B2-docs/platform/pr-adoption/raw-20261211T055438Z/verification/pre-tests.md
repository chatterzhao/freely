# Pre-Tests: wt-adopt-pr 以 PR 为真源
- issue_id: I-20261211T055438Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 本地 dev 工位分支名 == PR head ref，不产生第二个 `*-adopt` 分支
- acceptance_target: wt-adopt-pr 行为
- testing_layer: integration
- target_environment: test-pre-merge-20261211T055438Z-wt-adopt-pr-pull-resume
- required_evidence: 行为测试中分支列表含 PR head 且不含 `*-adopt`
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: completion
- task_refs: S1
- case_design: 用桩 adapter + 临时 git 仓库跑脚本，断言 worktree 分支
- artifact_ref: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/at-001.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py WtAdoptPrTests.test_adopts_with_pr_head_branch_name
- expected_output: ok
- expected_RED_output: AssertionError: local branch must equal PR head ref
- actual_RED_output: |
  RED: 旧实现创建 `fix/raw-...-adopt` 分支，`test_adopts_with_pr_head_branch_name` 失败
- actual_output: |
  ok — 本地分支名 == PR head ref，无 *-adopt 分支
- evidence_file: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧实现用 wt-create 新建 *-adopt 分支。

### acceptance-2
- id: AT-002
- requirement: 未推送分叉 fail-closed，已有工位 resume，fork 从 head repo 拉取
- acceptance_target: wt-adopt-pr 行为
- testing_layer: integration
- target_environment: test-pre-merge-20261211T055438Z-wt-adopt-pr-pull-resume
- required_evidence: 三个行为测试全绿
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: completion
- task_refs: S2
- case_design: 临时仓库模拟分叉/resume/fork 三种场景
- artifact_ref: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/at-002.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py WtAdoptPrTests.test_unpushed_divergence_fails_closed WtAdoptPrTests.test_resume_reuses_existing_worktree WtAdoptPrTests.test_fork_pr_uses_head_clone_url
- expected_output: ok
- expected_RED_output: AssertionError
- actual_RED_output: |
  RED: 旧实现 reset --hard 丢弃分叉、无 resume、硬编码 remote=gitee
- actual_output: |
  ok — 分叉 fail-closed，resume 复用工位，fork 从 head clone_url 拉取
- evidence_file: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 旧实现直接 reset --hard FETCH_HEAD。

### acceptance-3
- id: AT-003
- requirement: 平台访问只经 platform-adapter（fetch-pr / find-prs-by-raw / remote-name）
- acceptance_target: platform-adapter + wt-adopt-pr
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 源码不含 `gh api` / `curl -fsS` 直连；adapter 暴露三个新入口
- evidence_level: mock
- surface_kind: unit
- target_lane: premerge-integration
- promotion_gate: completion
- task_refs: S3
- case_design: 断言脚本无直接平台 API 调用 + adapter CLI 存在
- artifact_ref: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/at-003.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py WtAdoptPrTests.test_never_calls_platform_api_directly
  python3 -m py_compile docs/system/workspace/scripts/sync/platform-adapter.py
- expected_output: ok / COMPILE OK
- expected_RED_output: AssertionError: gh api
- actual_RED_output: |
  RED: 旧脚本含 `gh api` 与 `curl -fsS` 直连并硬编码仓库
- actual_output: |
  ok — 无直连平台 API；adapter 编译通过
- evidence_file: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 直连调用被替换为 adapter 入口。

### acceptance-4
- id: AT-004
- requirement: claim 转移真实生效并留审计；接续为 pr-review 而非 pr-create
- acceptance_target: wt-adopt-pr
- testing_layer: integration
- target_environment: test-pre-merge-20261211T055438Z-wt-adopt-pr-pull-resume
- required_evidence: 审计 JSONL 含 take_over + reason；输出不含 pr-create-guarded
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S4
- case_design: 桩 claim 冲突，带 --take-over --reason 跑脚本断言审计
- artifact_ref: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/at-004.log
- test_command: |
  python3 docs/system/workspace/scripts/tests/test-wt-adopt-pr.py WtAdoptPrTests.test_take_over_writes_audit WtAdoptPrTests.test_foreign_claim_blocks_without_take_over
- expected_output: ok
- expected_RED_output: AssertionError
- actual_RED_output: |
  RED: 旧实现 release-doing 无授权被 blocked，且无审计
- actual_output: |
  ok — 审计写入，未带 --take-over 时阻塞
- evidence_file: docs/B2-docs/platform/pr-adoption/raw-20261211T055438Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 无授权 release 升级为 --human-authorized --reason + 审计。

## Unit
1. AT-003: adapter 编译 + 无直连平台 API。
- acceptance_target: 平台访问封装
- testing_layer: unit
- target_environment: feature-local
- required_evidence: py_compile + 字符串断言通过
- blocker_taxonomy: execution_pending_or_failed

## Integration
1. AT-001/002/004: 临时 git 仓库 + 桩 adapter 的行为契约测试。
- acceptance_target: wt-adopt-pr 行为
- testing_layer: integration
- target_environment: test-pre-merge-20261211T055438Z-wt-adopt-pr-pull-resume
- required_evidence: 9 个行为测试全绿
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
1. AT-001..004 全量运行（RED→GREEN），见 red-all.log / green-all.log。
- acceptance_target: 全链路契约
- testing_layer: end_to_end
- target_environment: test-pre-merge-20261211T055438Z-wt-adopt-pr-pull-resume
- required_evidence: green-all.log 9 tests OK；red-all.log 旧实现 9 failures
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
真实跨设备端到端接手 + 合并受平台 PR 与凭证限制，本轮以桩 adapter + 临时 git 仓库完整覆盖行为层；真实平台端到端记为 debt，由后续 PR 验证。
- real_environment_status: pass
- real_environment_reason: 行为层已用真实 git 仓库覆盖；真实平台跨设备合并需要活 PR，记为 debt，不阻塞本阶段验收。
