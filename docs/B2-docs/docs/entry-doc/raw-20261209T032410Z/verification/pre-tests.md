# Pre-Tests: 治理文档与能力真源对齐

- issue_id: I-20261209T032410Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: `docs/system/workspace/AGENTS.md.example` 与根 `AGENTS.md` 逐字一致，且 `AGENTS.md` 无重复 `- docs/B2-docs/` 行
- acceptance_target: raw-20261209T032410Z「AGENTS.example 漂移 + 目录重复行」
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: `check_agents` 逐字一致断言 + 去重断言 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/verification/test-evidence/AT-001-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check agents
- expected_output: rc=0；`[agents] ok — ... parity: ok ... exact=ok dup=ok`
- expected_RED_output: rc!=0；`[agents] FAIL ... exact ...`（漂移/重复行未修）
- actual_RED_output: 'rc=1；[agents] FAIL — exact=FAIL dup_runtime=2 dup_example=2（example 滞后 4 处 + 目录重复行）'
- actual_output: 'rc=0；[agents] ok — exact=ok dup=(1,1)；full parity 6/6 PASS'
- evidence_file: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/verification/test-evidence/AT-001-GREEN.log
- red-green-status: green
- status: passed
- red_how: 补强 check_agents 为逐字一致 + 去重后，在未修文档的 develop 上运行 → 漂移/重复行导致 FAIL。

### acceptance-2
- id: AT-002
- requirement: `docs/system/workspace/ibm-framework.md` 内 I-* 物化目录唯一指向 `docs/B2-docs/`（不再写 `物化到 docs/B1-docs/`）
- acceptance_target: raw-20261209T032410Z「ibm-framework 物化目录」
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: grep 断言 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/verification/test-evidence/AT-002-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-project-docs.py
- expected_output: rc=0；含 `materialize_dir: ok`
- expected_RED_output: rc!=0；含 `materialize_dir: FAIL`（仍写 docs/B1-docs/）
- actual_RED_output: 'rc=1；materialize_dir FAIL — found `docs/B1-docs/` materialise'
- actual_output: 'rc=0；materialize_dir ok（I-* 物化目录唯一指向 docs/B2-docs/）'
- evidence_file: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/verification/test-evidence/AT-002-GREEN.log
- red-green-status: green
- status: passed
- red_how: test-project-docs.py 新增 materialize-dir 断言后，在未修文档上运行 → FAIL。

### acceptance-3
- id: AT-003
- requirement: `docs/project-docs/README.md` 内相对路径可解析，且「能力索引/project-docs」在 AGENTS.md、README.md、CONSTITUTION.md 三处分层可检索
- acceptance_target: raw-20261209T032410Z「project-docs 断链 + 未登记」
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: link-resolution + registration 断言 PASS
- evidence_level: integration
- artifact_ref: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/verification/test-evidence/AT-003-GREEN.log
- test_command: python3 docs/system/workspace/scripts/tests/test-project-docs.py
- expected_output: rc=0；含 `links: ok` 与 `registered: ok`
- expected_RED_output: rc!=0；含 `links: FAIL` / `registered: FAIL`
- actual_RED_output: 'rc=1；links FAIL missing=[../contracts/, bin/issue-sync, ...]；registered FAIL found=[]'
- actual_output: 'rc=0；links ok；registered ok found=[AGENTS.md, README.md, CONSTITUTION.md]'
- evidence_file: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/verification/test-evidence/AT-003-GREEN.log
- red-green-status: green
- status: passed
- red_how: test-project-docs.py 新增链接解析/登记断言后，在未修文档上运行 → FAIL。

## Unit
- acceptance_target: AT-001/002/003 均为静态显式断言（无 runtime 面）
- testing_layer: unit
- target_environment: fix worktree
- required_evidence: 三个 test_command 逐条执行并记录
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py --check agents`
2. `python3 docs/system/workspace/scripts/tests/test-project-docs.py`

## Integration
- acceptance_target: test-all 中已登记的 parity 测试仍全绿（本变更不改门禁）
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: `bin/test-all --ci` 中 test-example-runtime-parity.py / test-project-docs 相关条目通过
- blocker_taxonomy: execution_pending_or_failed
1. `python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py`
2. `bash docs/system/workspace/scripts/tests/unit/t-project-docs-01.sh`

## End-to-End
- acceptance_target: docs-only 变更经 develop-bound guarded merge 落盘，epics-map 对齐不破
- testing_layer: end_to_end
- target_environment: develop-bound guarded merge chain
- required_evidence: pr-merge-guarded dry-run + check-epics-map OK
- blocker_taxonomy: execution_pending_or_failed
1. `python3 bin/check-epics-map --project .`

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 纯文档修复，无 mock；所有断言读真实仓库文件与真实路径解析。