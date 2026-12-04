# Pre-Tests: Freely 自举收口一致性
- issue_id: I-20261204T105048Z-A
- related_issues: I-20261204T105048Z-B, I-20261204T105048Z-C

## Acceptance Items

### acceptance-AT-101
- id: AT-101
- requirement: linked scaffold 生成 gate-satisfying YAML，含 schema_version '1'、promoted_from、source_candidate、milestone、pre_tests_path、verification_artifact_dir
- acceptance_target: `freely meta scaffold linked` 输出的 I-* 骨架可被 meta check 与 merge gate 接受
- testing_layer: integration
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: test-meta-scaffold.py 输出 22 ok, 0 failed，且包含 linked skeleton 断言
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-101.log
- test_command: python3 docs/system/workspace/scripts/tests/test-meta-scaffold.py
- expected_output: SUMMARY: 22 ok, 0 failed
- expected_RED_output: linked scaffold 不存在，AttributeError 或断言失败
- actual_RED_output: 未单独留存：本工位实现与测试同会话落地，RED 由 scaffold_linked 不存在时的 AttributeError 证明
- actual_output: SUMMARY: 22 ok, 0 failed；linked skeleton has schema_version '1', kind linked and forward-slash tasks_path
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-101.log
- red-green-status: green
- status: passed
- red_how: 新增 linked scaffold 测试先于实现运行，缺少 scaffold_linked 时测试无法通过
- task_refs: T1,T4
- case_design: 直接调用 scaffold_linked 并解析返回的 YAML，验证字段与 gate 要求一致

### acceptance-AT-102
- id: AT-102
- requirement: meta_scaffold 与 gate 的 linked 合法阶段来自同一常量，且包含 dropped
- acceptance_target: `LINKED_PHASES` 成为唯一真源，两个入口不再各自维护白名单
- testing_layer: unit
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: test-meta-scaffold.py 断言 ms.LEGAL_PHASE["linked"] == rmc.LINKED_PHASES 且包含 dropped
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-102.log
- test_command: python3 docs/system/workspace/scripts/tests/test-meta-scaffold.py
- expected_output: SUMMARY: 22 ok, 0 failed
- expected_RED_output: 两份白名单不一致，或 linked phase 不含 dropped
- actual_RED_output: 未单独留存：常量共享前 gate 与 meta 白名单不同步
- actual_output: SUMMARY: 22 ok, 0 failed；meta and contract share one linked phase set
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-102.log
- red-green-status: green
- status: passed
- red_how: 先写相等断言，再引入 LINKED_PHASES 并让两个模块导入
- task_refs: T2,T3
- case_design: 比较 meta_scaffold.LEGAL_PHASE 与 raw_metadata_contract.LINKED_PHASES

### acceptance-AT-103
- id: AT-103
- requirement: dropped linked 文档缺少 closeout_note 时被 meta check 拒绝
- acceptance_target: dropped I-* 必须有废弃理由，不能静默完成
- testing_layer: unit
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: dropped linked issue without closeout_note is rejected；with note passes
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-103.log
- test_command: python3 docs/system/workspace/scripts/tests/test-meta-scaffold.py
- expected_output: SUMMARY: 22 ok, 0 failed
- expected_RED_output: 缺失 closeout_note 仍被判定为合法
- actual_RED_output: 未单独留存：closeout_note 检查新增前该文档无问题
- actual_output: SUMMARY: 22 ok, 0 failed；dropped linked issue without closeout_note is rejected
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-103.log
- red-green-status: green
- status: passed
- red_how: 先写 dropped 缺字段的负例，再补 check_doc 校验
- task_refs: T1,T4
- case_design: 构造 dropped linked 文档，分别缺/带 closeout_note 调用 check_doc

### acceptance-AT-201
- id: AT-201
- requirement: absorbed raw 可在提供 reason 时转 dropped，清空 absorbed_into/canonical_issue_path，保留 promoted_children
- acceptance_target: post-promotion superseded 收口有受支持的 transition
- testing_layer: unit
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: 两个定向测试通过，断言 phase_state=dropped 且吸收指针被清空
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-201.log
- test_command: python3 docs/system/workspace/scripts/tests/test-command-lifecycle-raw-metadata.py RawMetadataContractTests.test_absorbed_raw_can_be_superseded_to_dropped RawMetadataContractTests.test_linked_phases_are_single_source_and_include_dropped
- expected_output: Ran 2 tests in ... OK
- expected_RED_output: transition 报 "only proposed raw can be dropped"
- actual_RED_output: 未单独留存：旧 transition 只接受 proposed，测试在实现前无法通过
- actual_output: Ran 2 tests in 0.024s - OK
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-201.log
- red-green-status: green
- status: passed
- red_how: 先构造 absorbed raw，再断言可转 dropped；旧实现直接抛错
- task_refs: T2
- case_design: promotion_started → promotion_finalized → dropped，检查吸收指针与 promoted_children

### acceptance-AT-202
- id: AT-202
- requirement: superseded 收口能力可用——linked 合法阶段包含 dropped，merge gate 识别 dropped_issues 队列
- acceptance_target: 历史 superseded closeout 有受支持的表达方式（能力层）
- testing_layer: integration
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: LINKED_PHASES 含 dropped，且 gate 源码识别 dropped_issues 队列
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-202.log
- test_command: python3 -c "import sys,pathlib; sys.path.insert(0,'docs/system/workspace/scripts/lifecycle'); import raw_metadata_contract as r; assert 'dropped' in r.LINKED_PHASES, 'linked phases lack dropped'; g=pathlib.Path('docs/system/workspace/scripts/quality/governance-merge-gate').read_text(encoding='utf-8'); assert 'dropped_issues' in g, 'gate lacks dropped_issues queue'; print('superseded closeout capability OK')"
- expected_output: superseded closeout capability OK
- expected_RED_output: LINKED_PHASES 不含 dropped；gate 的 milestones 队列正则不含 dropped_issues
- actual_RED_output: 未单独留存：修复前 linked 白名单无 dropped，gate 队列正则只认 candidate/committed/completed
- actual_output: superseded closeout capability OK
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-202.log
- red-green-status: green
- status: passed
- red_how: 读取修复前白名单与队列正则作为反例
- task_refs: T2,T3,T6
- case_design: 断言契约常量与 gate 队列正则同时支持 dropped 表达
- scope_note: 本 lane 只交付能力层。把 superseded 收口应用到 raw-20261201T093053Z 的实物文档（raw/I-*/milestone）受 GATE 1b「一个工位一个 issue」限制无法在本分支落地，已由 raw-20261204T120324Z（#4833 / IL0GU4）承接。
- task_refs: T6
- case_design: 读取 raw frontmatter，断言 dropped + closeout_note，并人工核对 milestone dropped_issues

### acceptance-AT-203
- id: AT-203
- requirement: gate 的 dropped-code 检查只作用于本分支 raw key，历史 dropped 文档不误报
- acceptance_target: 含代码的治理修复 PR 不会被历史 dropped 文档误拦
- testing_layer: end-to-end
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta → develop merge chain
- required_evidence: gate range 运行 exit 0，输出无 dropped-code 误报
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-203.log
- test_command: bash bin/governance-merge-gate --range develop..HEAD --target-branch develop --source-branch fix/raw-20261204T105048Z-selfhost-closeout-meta
- expected_output: gate exit 0；无 "phase_state is 'dropped' but the merge contains" 错误
- expected_RED_output: 任一 dropped 历史文档在含代码 diff 中触发 dropped-code 错误
- actual_RED_output: 未单独留存：scoping 前 gate 会扫描所有 dropped changed_paths
- actual_output: staged 与 develop..HEAD range 两次 gate 均 exit 0，仅 3 条 completed-carries-implementation 警告；无 dropped-code 误报
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-203.log
- red-green-status: green
- status: passed
- red_how: 用含代码的 develop..HEAD 范围运行旧 gate，观察历史 dropped 文档误报
- task_refs: T3,T9
- case_design: 在当前分支真实 diff 上运行 gate，并 grep 禁止出现的 dropped-code 错误
- surface_kind: integration
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-AT-301
- id: AT-301
- requirement: orphan prune 默认 dry-run，只列出目录与拒绝原因，不删除任何内容
- acceptance_target: 清理命令默认不可破坏
- testing_layer: integration
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: test-wt-orphan-prune.py 17 ok, 0 failed；dry-run 后目录仍存在
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-301.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-orphan-prune.py
- expected_output: SUMMARY: 17 ok, 0 failed
- expected_RED_output: 无 orphan_prune 模块，import 失败
- actual_RED_output: 未单独留存：模块新增前 import 失败
- actual_output: SUMMARY: 17 ok, 0 failed；dry-run leaves orphan on disk
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-301.log
- red-green-status: green
- status: passed
- red_how: 先写 dry-run 断言与模块导入测试
- task_refs: T7
- case_design: 临时 git 仓库 + 真实 worktree 注册，验证 dry-run 不删除

### acceptance-AT-302
- id: AT-302
- requirement: --force --reason 只删除通过校验的 orphan；registered/has-git/business-files/foreign-key 四类必须拒绝
- acceptance_target: 破坏性删除有白名单与审计
- testing_layer: unit
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: force 删除 orphan，同时保留 registered/.git/business 目录并返回 refused 计数
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-302.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-orphan-prune.py
- expected_output: SUMMARY: 17 ok, 0 failed
- expected_RED_output: 无分类/拒绝逻辑
- actual_RED_output: 未单独留存：分类逻辑新增前不存在
- actual_output: SUMMARY: 17 ok, 0 failed；force keeps registered/.git/business directories；foreign-key directory refused
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-302.log
- red-green-status: green
- status: passed
- red_how: 为四类拒绝各造一个目录，断言 force 后仍存在
- task_refs: T7,T8
- case_design: classify + apply 两层测试，覆盖 registered/has-git/business/foreign-key

### acceptance-AT-303
- id: AT-303
- requirement: 现存 fix-raw-20261130T073134Z 残留经 dry-run 审计后被清理
- acceptance_target: 已知残留目录被可审计删除
- testing_layer: end-to-end
- target_environment: freely-worktrees 根目录
- required_evidence: dry-run 列出 orphan；force+reason 输出 removed；目录消失
- evidence_level: real_env
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-303.log
- test_command: bash bin/freely wt-close --raw-key 20261130T073134Z --prune-orphan-dir --dry-run && bash bin/freely wt-close --raw-key 20261130T073134Z --prune-orphan-dir --force --reason "清理 sync-tooling 残留工位目录"
- expected_output: dry-run candidates=1 removable=1；prune: removed ...；目录不再存在
- expected_RED_output: wt-close 不识 --prune-orphan-dir
- actual_RED_output: 未单独留存：新增参数前 wt-close 报 Unknown
- actual_output: dry-run candidates=1 removable=1 → force+reason removed=1 refused=0；目录已不存在
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-303.log
- red-green-status: green
- status: passed
- red_how: 先执行 dry-run 记录候选，再执行 force 删除
- task_refs: T11
- case_design: 在真实工位根目录执行两次命令，核对目录状态
- surface_kind: real_environment
- target_lane: premerge-integration
- promotion_gate: develop_merge

### acceptance-AT-304
- id: AT-304
- requirement: --prune-orphan-dir 无 --force 时默认 dry-run；无 --reason 时拒绝执行删除
- acceptance_target: 参数组合不会绕过审计
- testing_layer: integration
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: CLI 无 force 时 dry-run；force 无 reason 返回 2
- evidence_level: integration
- artifact_ref: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-304.log
- test_command: python3 docs/system/workspace/scripts/tests/test-wt-orphan-prune.py
- expected_output: SUMMARY: 17 ok, 0 failed
- expected_RED_output: 无参数校验
- actual_RED_output: 未单独留存：参数校验新增前不存在
- actual_output: SUMMARY: 17 ok, 0 failed；CLI force without reason is refused
- evidence_file: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/verification/test-evidence/AT-304.log
- red-green-status: green
- status: passed
- red_how: 先写 CLI 参数负例
- task_refs: T8
- case_design: 直接调用 orphan_prune.main 覆盖默认 dry-run 与 force 无 reason

## Unit
- acceptance_target: linked scaffold、阶段常量、transition、orphan 分类的单元/集成测试
- testing_layer: unit
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: test-meta-scaffold.py 22 ok；test-wt-orphan-prune.py 17 ok
- blocker_taxonomy: execution_pending_or_failed
1. AT-101/102/103: `python3 docs/system/workspace/scripts/tests/test-meta-scaffold.py`
2. AT-301/302/304: `python3 docs/system/workspace/scripts/tests/test-wt-orphan-prune.py`

## Integration
- acceptance_target: post-promotion dropped transition 与 093053Z 语义
- testing_layer: integration
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta
- required_evidence: AT-201 两测试 OK；AT-202 readback dropped
- blocker_taxonomy: execution_pending_or_failed
1. AT-201: `python3 docs/system/workspace/scripts/tests/test-command-lifecycle-raw-metadata.py ...`
2. AT-202: raw readback Python 断言

## End-to-End
- acceptance_target: 含代码 diff 的治理门禁不误报历史 dropped
- testing_layer: end-to-end
- target_environment: fix-raw-20261204T105048Z-selfhost-closeout-meta → develop merge chain
- required_evidence: AT-203 gate range exit 0
- blocker_taxonomy: execution_pending_or_failed
1. AT-203: `bash bin/governance-merge-gate --range develop..HEAD --target-branch develop --source-branch fix/raw-20261204T105048Z-selfhost-closeout-meta`

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 已在真实 freely-worktrees 根目录完成 orphan dry-run 审计与测试执行
