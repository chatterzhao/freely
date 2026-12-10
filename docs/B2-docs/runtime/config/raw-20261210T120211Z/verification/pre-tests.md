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
- artifact_ref: tests/test_project_root_relocation_repair.py
- test_command: python3 tests/test_project_root_relocation_repair.py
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
- artifact_ref: tests/test_project_root_relocation_repair.py
- test_command: python3 tests/test_project_root_relocation_repair.py
- expected_output: `all relocation-repair assertions passed`，exit 0
- expected_RED_output: 健康配置被改写或无候选时也写 config → AssertionError
- actual_RED_output: helper missing / baseline doctor hard-fail (见 test-evidence/*-red.log)
- actual_output: all assertions passed (见 test-evidence/*-green.log)
- evidence_file: docs/B2-docs/runtime/config/raw-20261210T120211Z/verification/test-evidence/acceptance-3.log
- red-green-status: green
- status: passed
- blocker: none
- red_how: fix — 实现前健康配置无 no-op 分支、无候选无失败分支；实现后两分支断言通过

## Unit / Integration / E2E 总览

- Unit：AT-001 / AT-003（helper 三分支）
- E2E：AT-002（真实迁移项目 doctor/live-status）
- 全部通过后方可进入 dev commit 与 pre-merge 验证。
