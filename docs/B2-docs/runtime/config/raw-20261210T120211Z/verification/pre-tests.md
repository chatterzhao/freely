# Pre-Tests: PROJECT_ROOT 迁移后受控自愈
- issue_id: I-20261210T120211Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: helper 在 PROJECT_ROOT 失效且 --project 有效时修正 config 并写审计
- acceptance_target: raw 验收「自愈 + 审计」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: A1,A2
- case_design: 构造临时 freely 项目，config PROJECT_ROOT 指向不存在目录，调用 project_root_repair.py；断言 config 被改为候选目录，审计 jsonl 有一行含 from/to/reason
- target_environment: fix-raw-20261210T120211Z-relocation-project-root-selfheal（feature-local）
- required_evidence: 三分支断言全部通过，exit 0
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/unit/test-project-root-repair.py
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-project-root-repair.py
- expected_output: `all relocation-repair assertions passed`，exit 0
- expected_RED_output: helper 文件不存在或 config 未被修正 → AssertionError / FileNotFoundError
- actual_RED_output: helper missing / baseline doctor hard-fail (见 test-evidence/*-red.log)
- actual_output: all assertions passed (见 test-evidence/*-green.log)
- evidence_file: docs/B2-docs/runtime/config/raw-20261210T120211Z/verification/test-evidence/acceptance-1.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 实现 helper 前运行单测报 helper missing（exit 1）；实现后三分支断言全绿

### acceptance-2
- id: AT-002
- requirement: 迁移后的项目执行 doctor / live-status 不再因 PROJECT_ROOT 硬失败
- acceptance_target: raw 验收「迁移后命令可用」
- testing_layer: end_to_end
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A3
- case_design: 复制 freely 项目模板到新目录，config PROJECT_ROOT 写旧路径，执行 `freely doctor --project <new>` 与 `freely live-status --project <new>`；断言不再出现 `PROJECT_ROOT directory does not exist`，且 config 被修正
- target_environment: test-pre-merge-20261210T120211Z-relocation-project-root-selfheal（premerge-integration）
- required_evidence: 两个命令 exit 0 且输出含 config 修复提示
- evidence_level: integration
- artifact_ref: docs/B2-docs/runtime/config/raw-20261210T120211Z/verification/test-evidence/acceptance-2.log
- test_command: bash docs/system/workspace/scripts/tests/test-freely-relocation-doctor-e2e.sh
- expected_output: `[PASS] doctor/live-status usable after relocation`，exit 0
- expected_RED_output: `PROJECT_ROOT directory does not exist` → exit 1
- actual_RED_output: helper missing / baseline doctor hard-fail (见 test-evidence/*-red.log)
- actual_output: all assertions passed (见 test-evidence/*-green.log)
- evidence_file: docs/B2-docs/runtime/config/raw-20261210T120211Z/verification/test-evidence/acceptance-2.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — develop 基线 doctor 报 PROJECT_ROOT directory does not exist（exit 1）；修复后 doctor/live-status 均可用

### acceptance-3
- id: AT-003
- requirement: 健康配置零写入；无候选时保留非零退出且提示正确路径
- acceptance_target: raw 验收「不扰动健康配置 + 失败可诊断」
- testing_layer: unit
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: develop_merge
- task_refs: A4
- case_design: (a) config PROJECT_ROOT 有效 → helper 输出 no-op，config 文件 mtime/内容不变；(b) 失效且无有效候选 → helper 返回 failed，不写 config
- target_environment: fix-raw-20261210T120211Z-relocation-project-root-selfheal（feature-local）
- required_evidence: 断言通过，exit 0
- evidence_level: mock
- artifact_ref: docs/system/workspace/scripts/tests/unit/test-project-root-repair.py
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-project-root-repair.py
- expected_output: `all relocation-repair assertions passed`，exit 0
- expected_RED_output: 健康配置被改写或无候选时也写 config → AssertionError
- actual_RED_output: helper missing / baseline doctor hard-fail (见 test-evidence/*-red.log)
- actual_output: all assertions passed (见 test-evidence/*-green.log)
- evidence_file: docs/B2-docs/runtime/config/raw-20261210T120211Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 实现前健康配置无 no-op 分支、无候选无失败分支；实现后两分支断言通过

## Unit
- acceptance_target: helper 三分支（noop / repair+audit / no-candidate）
- testing_layer: unit
- target_environment: fix-raw-20261210T120211Z-relocation-project-root-selfheal
- required_evidence: tests/test_project_root_relocation_repair.py 三分支断言通过
- blocker_taxonomy: execution_pending_or_failed
1. 运行 `python3 tests/test_project_root_relocation_repair.py`，断言 healthy no-op / repair+audit / no-candidate 三分支全绿（AT-001/AT-003）。

## Integration
- acceptance_target: 修复后重新 source config，下游命令读到修正后的 PROJECT_ROOT
- testing_layer: integration
- target_environment: fix-raw-20261210T120211Z-relocation-project-root-selfheal
- required_evidence: AT-001 单测断言 config 被 upsert 且 shell 侧 reload 生效
- blocker_taxonomy: execution_pending_or_failed
1. 在单测 Checkout 修复后的 config.toml 断言 PROJECT_ROOT 已更新，且审计 jsonl 含 from/to/reason/timestamp。

## End-to-End
- acceptance_target: 迁移项目的 doctor / live-status 可用，不再因 PROJECT_ROOT 硬失败
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T120211Z-relocation-project-root-selfheal
- required_evidence: test-freely-relocation-doctor-e2e.sh exit 0
- blocker_taxonomy: execution_pending_or_failed
1. 在 test 工位运行 `bash docs/system/workspace/scripts/tests/test-freely-relocation-doctor-e2e.sh`，断言 doctor/live-status 均可用且 config 被修正（AT-002）。

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 已在独立「活动扫码签到」dogfood 项目上执行真实目录迁移：doctor 触发 PROJECT_ROOT 自愈，config 更新且审计落盘；该场景与用户迁移/恢复项目同构，无仅测试环境才成立的假设
1. 合并后 post-merge followthrough 在 develop 上复核迁移项目 doctor 输出。
