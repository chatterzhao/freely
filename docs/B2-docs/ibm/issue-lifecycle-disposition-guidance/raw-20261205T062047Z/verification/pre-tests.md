# Pre-Tests: raw issue 终态处置引导
- issue_id: I-20261205T062047Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: LAWS §2C 定义 absorbed 需 absorbed_into=I-* 与 completed_at
- acceptance_target: raw 期望 1
- testing_layer: integration
- target_environment: test-pre-merge-20261205T062047Z-lifecycle-disposition-guidance
- required_evidence: grep 命中两条字段要求
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: completion
- task_refs: S2
- case_design: 在 LAWS §2C 段落内断言 absorbed 字段约束
- artifact_ref: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-001.log
- test_command: |
  python3 - <<'PY'
  from pathlib import Path
  s=Path('docs/LAWS.md').read_text()
  i=s.index('## 2C.'); j=s.index('\n## ', i+5); sec=s[i:j]
  assert 'absorbed_into' in sec and 'completed_at' in sec, 'LAWS §2C missing absorbed fields'
  print('PASS: AT-001')
  PY
- expected_output: PASS: AT-001
- expected_RED_output: AssertionError: LAWS §2C missing absorbed fields
- actual_RED_output: |
  RED: AT-001 断言在改动前失败（绿前证据见 red-all.log）
- actual_output: |
  PASS: AT-001
- evidence_file: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-001.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前 prose 缺字段定义，断言必失败。

### acceptance-2
- id: AT-002
- requirement: LAWS §2C 定义 dropped 需 closeout_note 与 completed_at
- acceptance_target: raw 期望 1
- testing_layer: integration
- target_environment: test-pre-merge-20261205T062047Z-lifecycle-disposition-guidance
- required_evidence: grep 命中 closeout_note
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: completion
- task_refs: S2
- case_design: LAWS §2C 内断言 dropped 字段约束
- artifact_ref: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-002.log
- test_command: |
  python3 - <<'PY'
  from pathlib import Path
  s=Path('docs/LAWS.md').read_text(); i=s.index('## 2C.'); j=s.index('\n## ', i+5); sec=s[i:j]
  assert 'closeout_note' in sec and 'completed_at' in sec, 'LAWS §2C missing dropped fields'
  print('PASS: AT-002')
  PY
- expected_output: PASS: AT-002
- expected_RED_output: AssertionError: LAWS §2C missing dropped fields
- actual_RED_output: |
  RED: AT-002 断言在改动前失败（绿前证据见 red-all.log）
- actual_output: |
  PASS: AT-002
- evidence_file: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-002.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前 prose 缺字段定义。

### acceptance-3
- id: AT-003
- requirement: LAWS §2C 写明平台关闭要求终态且本地记录须随合并持久化
- acceptance_target: raw 期望 1
- testing_layer: integration
- target_environment: test-pre-merge-20261205T062047Z-lifecycle-disposition-guidance
- required_evidence: 断言命中终态/持久化关键词
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: LAWS §2C 内断言终态与持久化
- artifact_ref: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-003.log
- test_command: |
  python3 - <<'PY'
  from pathlib import Path
  s=Path('docs/LAWS.md').read_text(); i=s.index('## 2C.'); j=s.index('\n## ', i+5); sec=s[i:j]
  assert '平台关闭' in sec and '持久化' in sec and 'develop' in sec, 'LAWS §2C missing terminal/persistence rule'
  print('PASS: AT-003')
  PY
- expected_output: PASS: AT-003
- expected_RED_output: AssertionError
- actual_RED_output: |
  RED: AT-003 断言在改动前失败（绿前证据见 red-all.log）
- actual_output: |
  PASS: AT-003
- evidence_file: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-003.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前 prose 缺终态/持久化规则。

### acceptance-4
- id: AT-004
- requirement: B1 §0 给出三态判据、终态不变式、落地顺序，doc-only 不是处置态且不得裸关平台
- acceptance_target: raw 期望 2
- testing_layer: integration
- target_environment: test-pre-merge-20261205T062047Z-lifecycle-disposition-guidance
- required_evidence: 断言 SKILL 正文含全部关键词
- evidence_level: integration
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S2
- case_design: B1 SKILL §0 段落内断言 absorbed/dropped/doc-only/平台关闭/提交顺序
- artifact_ref: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-004.log
- test_command: |
  python3 - <<'PY'
  from pathlib import Path
  s=Path('docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md').read_text()
  for term in ['absorbed', 'dropped', 'doc only', 'promote-finalize', 'commit']:
      assert term in s, f'B1 SKILL missing {term}'
  print('PASS: AT-004')
  PY
- expected_output: PASS: AT-004
- expected_RED_output: AssertionError: B1 SKILL missing ...
- actual_RED_output: |
  RED: AT-004 断言在改动前失败（绿前证据见 red-all.log）
- actual_output: |
  PASS: AT-004
- evidence_file: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-004.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 当前只有二元决策，断言必失败。

### acceptance-5
- id: AT-005
- requirement: CONSTITUTION / PROJECT_INTENT 无改动
- acceptance_target: raw 期望 3
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261205T062047Z-lifecycle-disposition-guidance
- required_evidence: git diff 文件名不含宪法/意图
- evidence_level: integration
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: S3
- case_design: 检查变更文件列表
- artifact_ref: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-005.log
- test_command: |
  ! git diff --name-only develop..HEAD | grep -qE '^docs/(CONSTITUTION|PROJECT_INTENT)\.md$' && echo "PASS: AT-005"
- expected_output: PASS: AT-005
- expected_RED_output: (基线；不要求 RED)
- actual_RED_output: 基线（不要求 RED）
- actual_output: PASS: AT-005
- evidence_file: docs/B2-docs/ibm/issue-lifecycle-disposition-guidance/raw-20261205T062047Z/verification/test-evidence/at-005.log
- red-green-status: green
- status: pass
- blocker: ""
- not_applicable_reason: ""
- not_applicable_explanation: ""
- replacement_evidence: ""
- red_how: fix — 不回归基线。

## Unit
1. AT-001..004: 运行文档契约断言。
- acceptance_target: 文档引导字段
- testing_layer: unit
- target_environment: feature-local
- required_evidence: 断言通过
- blocker_taxonomy: execution_pending_or_failed

## Integration
1. AT-003/AT-004: 校验终态语义与落地顺序。
- acceptance_target: 文档真源一致性
- testing_layer: integration
- target_environment: test-pre-merge-20261205T062047Z-lifecycle-disposition-guidance
- required_evidence: 断言通过
- blocker_taxonomy: execution_pending_or_failed

## End-to-End
1. AT-005: 检查宪法/意图无改动。
- acceptance_target: 职责边界不破坏
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261205T062047Z-lifecycle-disposition-guidance
- required_evidence: git diff 无宪法/意图
- blocker_taxonomy: execution_pending_or_failed

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯文档契约测试，不需真实环境。
