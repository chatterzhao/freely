# Pre-Tests: I-* 模板验收章节使用 pre_tests_path 真源
- issue_id: I-20261210T050124Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `scaffold_linked()` 生成的 I-* 正文「验收」章节使用传入的 `pre_tests_path`
- acceptance_target: raw-20261210T050124Z 验收 1（新建 I-* 的验收章节路径从文档目录可达，含完整 pre_tests_path）
- testing_layer: unit
- target_environment: feature-local（fix-raw-20261210T050124Z-pretests-link-path）
- required_evidence: `test-meta-scaffold.py` 断言 `## 验收` 段包含传入的 pre_tests_path，且不再出现裸 `verification/pre-tests.md`
- evidence_level: mock
- artifact_ref: docs/B2-docs/ibm/b2-governance/raw-20261210T050124Z/verification/test-evidence/at001-green.log
- test_command: `python3 docs/system/workspace/scripts/tests/test-meta-scaffold.py`
- expected_output: 全部 `[ok]`，末尾 `OK=... BAD=0`，退出码 0
- expected_RED_output: `[FAIL] linked acceptance section references pre_tests_path` 出现，BAD>0，退出码非 0
- actual_RED_output: SUMMARY: 22 ok, 2 failed；出现 `[FAIL] linked acceptance section references pre_tests_path` 与 `[FAIL] linked acceptance section does not use bare relative pre-tests path`，退出码 1
- actual_output: SUMMARY: 24 ok, 0 failed，退出码 0
- evidence_file: docs/B2-docs/ibm/b2-governance/raw-20261210T050124Z/verification/test-evidence/at001-green.log
- red-green-status: green
- status: pass
- blocker: execution_pending_or_failed
- red_how: fix 复现——先在 test-meta-scaffold.py 增加断言（要求验收章节含 pre_tests_path），未改 scaffold_linked 前运行必 FAIL（当前硬编码相对路径）→ RED；改 scaffold_linked 后 → GREEN

### acceptance-2
- id: AT-002
- requirement: `freely meta scaffold linked` CLI 端到端输出的验收章节链接可达
- acceptance_target: raw-20261210T050124Z 验收 2（scaffold 输出含完整 pre_tests_path）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T050124Z-pretests-link-path
- required_evidence: CLI 输出中的 `## 验收` 段包含 `--pre-tests-path` 传入值，且不出现裸 `verification/pre-tests.md`
- evidence_level: integration
- artifact_ref: docs/B2-docs/ibm/b2-governance/raw-20261210T050124Z/verification/test-evidence/at002-green.log
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A1-A3
- case_design: 通过真实 bin/freely meta scaffold linked 入口生成骨架，断言验收章节链接为仓库根相对的可达路径
- test_command: `bash -c './bin/freely meta scaffold linked --key 20261210T999999Z --issue I-20261210T999999Z-A --title t --milestone M-20261210T999999Z-A --pre-tests-path docs/B2-docs/ibm/b2-governance/raw-20261210T999999Z/verification/pre-tests.md --verification-dir docs/B2-docs/ibm/b2-governance/raw-20261210T999999Z/code-reviews > /tmp/at002.out 2>/dev/null; grep -q "见 \`docs/B2-docs/ibm/b2-governance/raw-20261210T999999Z/verification/pre-tests.md\`" /tmp/at002.out && ! grep -q "见 \`verification/pre-tests.md\`" /tmp/at002.out'`
- expected_output: 命令整体退出码 0（输出含完整 pre_tests_path 且无裸相对路径）
- expected_RED_output: 输出只含 `见 \`verification/pre-tests.md\``，grep 失败 → 退出码非 0
- actual_RED_output: 验收章节为 `见 \`verification/pre-tests.md\``，grep 完整路径失败，退出码 1
- actual_output: 验收章节为 `见 \`docs/B2-docs/ibm/b2-governance/raw-20261210T999999Z/verification/pre-tests.md\``，退出码 0
- evidence_file: docs/B2-docs/ibm/b2-governance/raw-20261210T050124Z/verification/test-evidence/at002-green.log
- red-green-status: green
- status: pass
- blocker: execution_pending_or_failed
- red_how: 用真实 CLI 生成骨架，改动前输出硬编码相对路径 → RED；改动后输出完整路径 → GREEN

## Unit
- acceptance_target: `scaffold_linked()` 正文与 frontmatter 的 pre_tests_path 一致性
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: test-meta-scaffold.py 断言通过
- blocker_taxonomy: execution_pending_or_failed
1. 断言 `## 验收` 段包含预置的 pre_tests_path
2. 断言输出不含裸 `verification/pre-tests.md`

## Integration
- acceptance_target: bin/freely meta scaffold linked CLI 传递 pre_tests_path 到正文
- testing_layer: integration
- target_environment: test-pre-merge-20261210T050124Z-pretests-link-path
- required_evidence: AT-002 命令退出码 0
- blocker_taxonomy: execution_pending_or_failed
1. 执行 AT-002 命令并记录 /tmp/at002.out

## End-to-End
- acceptance_target: 新建 I-* 文档的验收链接从 issues/ 目录可达
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T050124Z-pretests-link-path → develop merge chain
- required_evidence: AT-002 GREEN + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 执行 AT-002（真实 CLI 生成骨架并 grep 校验）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: AT-002 在 test-pre-merge 工位用真实 `bin/freely meta scaffold linked` 入口生成骨架并校验验收章节链接（真实二进制、非 mock），证据 at002-green.log。