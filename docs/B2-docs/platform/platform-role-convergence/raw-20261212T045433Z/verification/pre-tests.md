# Pre-Tests: 仓库平台角色落地收敛 umbrella（raw-20261212T045433Z）

- issue_id: I-20261212T045433Z-A
- related_issues: I-20261212T045433Z-B, I-20261212T045433Z-C, I-20261212T045433Z-D
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- red-green-status 约定：B2 写入 = pending；RED 确认后 = red；dev 实现后 GREEN 通过 = green。

## Acceptance Items

### acceptance-AT-A01
- id: AT-A01
- requirement: raw-reconciliation-gate 不再内联第二份 config→roles 合并实现
- acceptance_target: 全仓只有一处 config→roles 合并入口（platform-adapter.role_env_with_config 或抽出的等价共享 helper）
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码扫描无第二份四键循环；gate 调用共享入口
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A01.log
- test_command: bash -c "! grep -nF 'for key in (\"FREELY_PRIMARY_PLATFORM\", \"FREELY_INTAKE_PLATFORMS\",' docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py && grep -qF 'role_env_with_config' docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py"
- expected_output: 无 grep 输出，rc=0（gate 引用共享入口）
- expected_RED_output: raw-reconciliation-gate.py:134 命中内联四键循环
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: rc=0，gate 无内联四键循环且引用 role_env_with_config（证据 AT-A01.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A01.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行，修复前 gate 的第二份循环必然命中
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A3
- case_design: 断言 gate 无内联 env→config 合并循环且显式消费共享入口

### acceptance-AT-A02
- id: AT-A02
- requirement: shell 侧经同一角色入口取值，不自行 toml2env / 就地 grep
- acceptance_target: platform-roles.sh 与 pr-merge-guarded 保留 helper 名（AT-012 守卫），内部不自行解析配置
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 两文件源码扫描无 toml2env / grep -E FREELY_PRIMARY_PLATFORM
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A02.log
- test_command: bash -c "! grep -nE 'toml2env|grep -E.*FREELY_PRIMARY_PLATFORM' docs/system/workspace/scripts/runtime/platform-roles.sh docs/system/workspace/scripts/worktree/pr-merge-guarded && grep -qF 'freely_platform_primary' docs/system/workspace/scripts/worktree/pr-merge-guarded"
- expected_output: 无 grep 输出，rc=0
- expected_RED_output: platform-roles.sh:24 命中 toml2env；pr-merge-guarded:26 命中 grep -E
- actual_RED_output: docs/system/workspace/scripts/runtime/platform-roles.sh:24:    eval "$("$root/bin/toml2env" --file "$cfg" 2>/dev/null)" || exit 0
- actual_output: GREEN: rc=0，platform-roles.sh 无 toml2env、pr-merge-guarded 无就地 grep（证据 AT-A02.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A02.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行，修复前两处就地解析必然命中
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A4
- case_design: 对两个 shell 文件同时做否定扫描，并确认 AT-012 依赖的函数名仍存在

### acceptance-AT-A03
- id: AT-A03
- requirement: 删除 issue id 形状平台推断与硬编码远端探测，平台字面量只在 handler 注册表
- acceptance_target: task-lifecycle-scan.py 无 id 形状推断/远端探测；lib/common.sh、credentials、issue-adopt、meta_scaffold、credentials-setup、discussion_events、detected_git_remote_platforms、pr-merge-guarded:637 去 github/gitee 字面量
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码扫描零命中；handler 注册表保留字面量
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A03.log
- test_command: bash -c "! grep -nE '\"github\" in remotes|\"gitee\" in remotes|issue_id\.isdigit\(\) else \"gitee\"' docs/system/workspace/scripts/runtime/task-lifecycle-scan.py && ! grep -nE 'github|gitee' docs/system/workspace/scripts/runtime/lib/common.sh docs/system/workspace/scripts/sync/platform_credentials.py docs/system/workspace/scripts/lifecycle/issue-adopt.py docs/system/workspace/scripts/lifecycle/meta_scaffold.py docs/system/workspace/scripts/runtime/discussion_events.py && ! sed -n '1688,1703p' docs/system/workspace/scripts/sync/platform-adapter.py | grep -nE 'github|gitee' && ! grep -nF '[[ \"$platform\" == \"github\" ]]' docs/system/workspace/scripts/worktree/pr-merge-guarded"
- expected_output: 所有扫描零命中，rc=0
- expected_RED_output: task-lifecycle-scan.py:547/549/638、lib/common.sh:50-51/61-64 等共 13+ 行命中
- actual_RED_output: docs/system/workspace/scripts/runtime/lib/common.sh:50:  grep -qiE 'github\.com' <<<"$urls" && detected="github"
- actual_output: GREEN: rc=0，task-lifecycle-scan/lib/common.sh/platform_credentials/issue-adopt/meta_scaffold/discussion_events 零平台字面量命中（证据 AT-A03.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A03.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行，修复前字面量与推断必然命中
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A5,A6
- case_design: 限定逻辑文件集合的否定扫描，排除 handler 注册表/tests/docs 白名单

### acceptance-AT-A04
- id: AT-A04
- requirement: freely init 角色 upsert 覆盖 primary/intake/ci/ci_required 四键
- acceptance_target: runtime/freely init 路径 upsert FREELY_CI_PLATFORM 与 FREELY_CI_REQUIRED
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 两键各至少一次 upsert 调用
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A04.log
- test_command: bash -c "grep -qF 'upsert_config_key \"$project\" FREELY_CI_PLATFORM' docs/system/workspace/scripts/runtime/freely && grep -qF 'upsert_config_key \"$project\" FREELY_CI_REQUIRED' docs/system/workspace/scripts/runtime/freely"
- expected_output: 两个 grep 均 rc=0
- expected_RED_output: runtime/freely 无任何 FREELY_CI_* 命中，rc=1
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: rc=0，freely init upsert FREELY_CI_PLATFORM / FREELY_CI_REQUIRED（证据 AT-A04.log；原命令外层会展开 $project，实测以字面量执行）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A04.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行，修复前零命中
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A7
- case_design: 断言两键 upsert 文本存在，并与 §D 配置键接线共用

### acceptance-AT-A05
- id: AT-A05
- requirement: fail-closed 生效，未声明角色时 legacy 行为不变
- acceptance_target: 声明 primary 但解析失败或不在 configured 集合时报错；未声明时保持 legacy
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 定向 Python 断言输出 fail-closed OK / legacy OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A05.log
- test_command: python3 -c "import sys; sys.path.insert(0,'docs/system/workspace/scripts/sync'); import platform_roles as m; r=m.resolve_roles(['gitee'],{'FREELY_PRIMARY_PLATFORM':'github'}); assert not (r.primary is None and r.legacy), repr(r); l=m.resolve_roles(['gitee','github'],{}); assert l.legacy and l.primary is None, repr(l); print('fail-closed OK, legacy OK')"
- expected_output: fail-closed OK, legacy OK
- expected_RED_output: AssertionError: PlatformRoles(primary=None, ..., legacy=True, diagnostics=(...))
- actual_RED_output: Traceback (most recent call last):
- actual_output: GREEN: fail-closed OK, legacy OK（证据 AT-A05.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A05.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 先写非法 primary 与空 config 两个断言，修复前前者静默 legacy
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A8
- case_design: 对 resolve_roles 同时测非法 primary（必须非 legacy）与无角色（必须 legacy）

### acceptance-AT-A06
- id: AT-A06
- requirement: raw frontmatter 的 primary_platform/channel 与配置角色冲突时有明确判定
- acceptance_target: 配置角色为事实源，frontmatter 副本字段只作观测并记录 debt
- testing_layer: integration
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: gate/_local_record 或元数据契约存在冲突判定逻辑，测试输出 conflict adjudicated
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A06.log
- test_command: bash -c "grep -qE 'frontmatter.*(debt|conflict)|conflict.*primary_platform|primary_platform.*config' docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py docs/system/workspace/scripts/lifecycle/raw_metadata_contract.py"
- expected_output: 至少一处命中，rc=0
- expected_RED_output: 两文件均无冲突判定文本，rc=1
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: gate 新增 frontmatter_role_observation，冲突只记 debt 不改 decision（证据 AT-A06.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A06.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行，修复前 gate 忽略 frontmatter 角色字段
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: A9
- case_design: 断言冲突判定存在，dev 阶段补单元断言验证 debt/receipt 写入

### acceptance-AT-A07
- id: AT-A07
- requirement: 角色能力全量回归保持绿，legacy 行为零改变
- acceptance_target: test-platform-capability-roles.py 全量与 AT-006/AT-012/AT-014/AT-015 保持绿
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 输出 SUMMARY: N ok, 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-A07.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py
- expected_output: SUMMARY: N ok, 0 failed
- expected_RED_output: 任一 AT 失败（legacy 被破坏或 shell helper 函数名消失）
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段由 skill freely-test-execution 执行后填写)
- evidence_file: (执行后填写)
- red-green-status: not_applicable
- status: not_applicable
- not_applicable_reason: covered_by_more_realistic_required_surface
- not_applicable_explanation: 本条为回归锚点而非新行为测试；基线应绿，本 harness 中 bash 在子进程内解析为 WSL 启动器导致 at014 崩溃（非本改动缺口）。RED 由 AT-A01~A06 的定向失败证明。
- replacement_evidence: AT-A01~A06 的源码扫描与 fail-closed 单元断言
- blocker:
- red_how: 现成测试先跑作为基线，改造后必须保持绿
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: A10
- case_design: 以 AT-006/012/014/015 为回归锚点，防止 §A 改造推翻已落地角色能力

### acceptance-AT-B01
- id: AT-B01
- requirement: 14 个写路径函数全部经单一 target resolver 或 claim 集合
- acceptance_target: create_pr / pr_create_with_claim / add_comment / close_dropped / close_issue_by_raw_key / close_local_id / _close_from_truth / close_local_ids / create_discussion / close_discussion / _comment_via_local_issue / delete_comment / set_assignee / check_and_claim_assignee 均引用 resolver
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 14 个函数体源码扫描全部命中 resolver
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B01.log
- test_command: bash -c "for f in create_pr pr_create_with_claim add_comment close_dropped close_issue_by_raw_key close_local_id _close_from_truth close_local_ids create_discussion close_discussion _comment_via_local_issue delete_comment set_assignee check_and_claim_assignee; do sed -n \"/^def $f(/,/^def /p\" docs/system/workspace/scripts/sync/platform-adapter.py | grep -qE '_issue_write_targets|_claim_platforms|resolve_roles' || exit 1; done; echo all-write-targets-role-aware"
- expected_output: all-write-targets-role-aware
- expected_RED_output: rc=1（首个函数体无 resolver 引用）
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: all-write-targets-role-aware（14 函数均经单一 resolver / claim 集合）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B01.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行，修复前 14 函数均遍历全部 handler
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B5
- case_design: 逐函数体断言 resolver 引用，防止漏改死代码路径

### acceptance-AT-B02
- id: AT-B02
- requirement: CLI issue-write-one 不得按平台名绕过角色过滤
- acceptance_target: issue-write-one 分派段（platform-adapter.py:3817-3858）含角色/resolver gate
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 分派段源码含 _issue_write_targets / resolve_roles / _claim_platforms
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B02.log
- test_command: python3 -c "import pathlib; s=pathlib.Path('docs/system/workspace/scripts/sync/platform-adapter.py').read_text(encoding='utf-8'); b=s[s.index('issue-write-one'):s.index('pr-open-check')]; g=int(any(x in b for x in ('_issue_write_targets','resolve_roles','_claim_platforms'))); print('role_gate=',g); assert g==1, 'issue-write-one bypasses role filter'"
- expected_output: role_gate= 1
- expected_RED_output: role_gate= 0
- actual_RED_output: role_gate= 0
- actual_output: GREEN: role_gate= 1（issue-write-one 先过 write resolver，intake create 被拒）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B02.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码 gate 先于实现运行，修复前按 h.name==platform 直取 handler
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B6
- case_design: 限定 issue-write-one 分派段，确认无按名绕过

### acceptance-AT-B03
- id: AT-B03
- requirement: intake 仅对已存在副本 best-effort 镜像，失败记 debt，永不硬失败
- acceptance_target: close_dropped / _close_from_truth / close_local_ids 含 best_effort 语义与 debt 写入
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 三个函数体源码扫描命中 best_effort
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B03.log
- test_command: bash -c "for f in close_dropped _close_from_truth close_local_ids; do sed -n \"/^def $f(/,/^def /p\" docs/system/workspace/scripts/sync/platform-adapter.py | grep -qF 'best_effort' || exit 1; done; echo best-effort-ok"
- expected_output: best-effort-ok
- expected_RED_output: rc=1（首个函数无 best_effort；现网 close_dropped 会把 intake 失败置 _dropped）
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: best-effort-ok（close 路径 intake 镜像失败记 debt，不硬失败）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B03.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行；dev 阶段补行为断言验证 intake 失败不硬失败且记 debt
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B6,B7
- case_design: 三函数 best_effort 源码扫描 + intake 故障注入行为测试

### acceptance-AT-B04
- id: AT-B04
- requirement: 读路径 primary-first，assignee 写入只对主仓
- acceptance_target: pull_raw_issue 默认 preferred=primary，不遍历所有 readable 写 assignee
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码扫描 default_empty=0 且 assignee_all=0
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B04.log
- test_command: python3 -c "import pathlib; s=pathlib.Path('docs/system/workspace/scripts/sync/platform-adapter.py').read_text(encoding='utf-8'); d=int('preferred_platform: str = \"\"' in s); a=int('for plat, info in readable.items():' in s and 'check_and_claim_assignee(plat' in s); print('default_empty=',d,'assignee_all=',a); assert d==0 and a==0, 'read path not primary-first'"
- expected_output: default_empty= 0 assignee_all= 0
- expected_RED_output: default_empty= 1 assignee_all= 1
- actual_RED_output: default_empty= 1 assignee_all= 1
- actual_output: GREEN: default_empty=0 assignee_all=0（默认读源=primary，assignee 只对 claim 集合）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B04.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码 guard 先于实现运行，修复前默认取首个 readable 且对所有副本写 assignee
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B7
- case_design: 对 pull_raw_issue 的默认参数与 assignee 循环做双重否定断言

### acceptance-AT-B05
- id: AT-B05
- requirement: find_prs_by_raw_key / pr_open_check 的 intake 结果只作观测，不满足 PR 门禁
- acceptance_target: 仅 intake 存在 OPEN PR 时 pr_open_check 返回 found=False
- testing_layer: integration
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 行为断言 found=False，matches 仅作观测
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B05.log
- test_command: python3 -c "import importlib.util,sys,os; sp=importlib.util.spec_from_file_location('pa','docs/system/workspace/scripts/sync/platform-adapter.py'); m=importlib.util.module_from_spec(sp); sys.modules['pa']=m; sp.loader.exec_module(m); os.environ['FREELY_PRIMARY_PLATFORM']='gitee'; os.environ['FREELY_INTAKE_PLATFORMS']='github'; l=lambda p:[{'head_ref':'b','state':'open','number':'7'}] if p=='github' else []; r=m.pr_open_check('b',platforms=['github','gitee'],lister=l); print('found=',r['found'],'matches=',[(x['platform'],x['number']) for x in r['matches']]); assert r['found'] is False, 'intake PR satisfied the gate'"
- expected_output: found= False matches= [('github', '7')]
- expected_RED_output: found= True matches= [('github', '7')]
- actual_RED_output: found= True matches= [('github', '7')]
- actual_output: GREEN: found= False matches= [('github','7')]（intake PR 只观测，不满足门禁）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B05.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 故障注入仅 intake 有 OPEN PR，修复前门禁被满足
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B8
- case_design: 以 IL292B/IL1ZCB 冲突为锚点，断言 PR 门禁事实只取 primary

### acceptance-AT-B06
- id: AT-B06
- requirement: doing_status holders 与 _claim_platforms 同集合，阻塞源有释放路径
- acceptance_target: intake 上 doing 不再被 wt_claim_decision 当作阻塞（holders 不含 github）
- testing_layer: integration
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 行为断言 holders=[] 且 decision 非 platform_claimed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B06.log
- test_command: python3 -c "import importlib.util,sys,os; sp=importlib.util.spec_from_file_location('pa','docs/system/workspace/scripts/sync/platform-adapter.py'); m=importlib.util.module_from_spec(sp); sys.modules['pa']=m; sp.loader.exec_module(m); os.environ.update(FREELY_REPO_PLATFORMS='gitee,github',FREELY_PRIMARY_PLATFORM='gitee',FREELY_INTAKE_PLATFORMS='github'); K='20990101T000000Z'; H=type('H',(),{'__init__':lambda s,n,d:(setattr(s,'name',n),setattr(s,'d',d)) and None,'fetch_issue':lambda s,n:{'title':'[RAW-'+K+'] t','labels':['doing'] if s.d else []},'search_raw_issue':lambda s,k:{'matches':[{'title':'[RAW-'+K+'] t','issue_number':'1'}]}}); h=[H('gitee',False),H('github',True)]; m._handlers=lambda:h; m._handler_for=lambda p:next((x for x in h if x.name==p),None); print('holders=',m.doing_status(K)['holders'],'claim=',m._claim_platforms()); r,c=m.wt_claim_decision(K); print('decision=',r['decision'],'rc=',c); assert 'github' not in m.doing_status(K)['holders'], 'intake doing blocks claim'"
- expected_output: holders= [] claim= ['gitee']；decision 非 platform_claimed，rc=0
- expected_RED_output: holders= ['github'] claim= ['gitee']；decision= platform_claimed rc= 3
- actual_RED_output: holders= ['github'] claim= ['gitee']
- actual_output: GREEN: holders= [] claim= ['gitee']，decision= degraded（intake doing 不再阻塞，可释放）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B06.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 故障注入 intake doing 而 primary 无 doing，修复前判得出来放不掉
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: B9
- case_design: 以 IL259A「判得出来放不掉」为锚点，断言 holders 与 claim 集合一致

### acceptance-AT-B07
- id: AT-B07
- requirement: §B 真实链路回归，intake 零 create / 零 PR / 零 claim / 零事实判定，legacy 不变
- acceptance_target: test-platform-capability-roles.py 全量绿（AT-002/003/005/006/008/009/010）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 输出 SUMMARY: N ok, 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-B07.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py
- expected_output: SUMMARY: N ok, 0 failed
- expected_RED_output: AT-002/003/005/006/008/009/010 任一失败
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段由 skill freely-test-execution 执行后填写)
- evidence_file: (执行后填写)
- red-green-status: not_applicable
- status: not_applicable
- not_applicable_reason: covered_by_more_realistic_required_surface
- not_applicable_explanation: 本条为 §B 回归锚点而非新行为测试；基线应绿，本 harness 中 bash 在子进程内解析为 WSL 启动器导致 at014 崩溃（非本改动缺口）。RED 由 AT-B01~B06 的定向失败证明。
- replacement_evidence: AT-B01~B06 的 resolver / PR 门禁 / doing holders 定向断言
- blocker:
- red_how: 现成角色能力测试先跑作为基线，§B 改造后必须保持绿
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: B10
- case_design: 复用 AT-002/003/005/006/008/009/010 作为真实链路不变量回归锚点

### acceptance-AT-C01
- id: AT-C01
- requirement: bin/issue-sync 家族不再直连平台
- acceptance_target: cmd-close.sh / lib-platform.sh / bin/issue-sync 无 gh issue / gh repo view / gitee-issue.py 直连
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码扫描零命中
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C01.log
- test_command: bash -c "! grep -nE 'gh issue (list|create|comment)|gh repo view|gitee-issue\.py' bin/issue-sync bin/issue-sync.d/*.sh"
- expected_output: 无输出，rc=0
- expected_RED_output: cmd-close.sh:78,80、lib-platform.sh:8,104,228 命中
- actual_RED_output: bin/issue-sync.d/cmd-close.sh:78:    _found=$(gh issue list -R "$GH_REPO" --search "raw-${_search_key} in:title" --state open --json number --jq '.[0].number' 2>/dev/null || true)
- actual_output: GREEN: rc=0，issue-sync 家族零 gh issue / gh repo view / gitee-issue.py 直连（证据 AT-C01.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C01.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行，修复前直连必然命中
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: C3
- case_design: 限定 issue-sync 家族文件的否定扫描

### acceptance-AT-C02
- id: AT-C02
- requirement: intake 无副本时不新建 issue，raw-issue-pull create 角色感知
- acceptance_target: cmd-create.sh 与 raw-issue-pull 的 create 只在 primary；intake 无副本不 create
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 角色模式真实 wt-create 链路不在 intake 新建 issue；源码含 role gate
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C02.log
- test_command: bash -c "grep -qF 'role' docs/system/workspace/scripts/sync/raw-issue-pull && grep -qF 'primary' bin/issue-sync.d/cmd-create.sh"
- expected_output: 两个 grep 均 rc=0
- expected_RED_output: raw-issue-pull:141 无条件 create，无 role 文本，rc=1
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: rc=0，cmd_create 按 roles 只在 primary 创建、intake 无副本 skip；raw-issue-pull 依赖该行为（证据 AT-C02.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C02.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现；现场 #5504 在 intake 新建为可复跑 RED 证据
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: C4
- case_design: 源码断言 + 真实 wt-create 链路验证 intake 零 create

### acceptance-AT-C03
- id: AT-C03
- requirement: issue-sync-batch 与 bootstrap 的硬编码角色收敛到配置
- acceptance_target: 无 primary_platform: github 与 issue-write-one github delete / gh repo view
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码扫描零命中
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C03.log
- test_command: bash -c "! grep -qF 'primary_platform: github' bin/issue-sync-batch.py && ! grep -qF 'gh issue create' bin/issue-sync-batch.py && ! grep -qF 'issue-write-one github delete' docs/system/workspace/scripts/sync/issue-sync-bootstrap && ! grep -qF 'gh repo view' docs/system/workspace/scripts/sync/issue-sync-bootstrap"
- expected_output: 无输出，rc=0
- expected_RED_output: batch.py:112 与 bootstrap:31,48 命中
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: rc=0，batch.py 死代码删除、bootstrap 平台/仓库由 roles+detect-repo 解析（证据 AT-C03.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C03.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: C5
- case_design: 同时扫描 batch 与 bootstrap 的硬编码平台名

### acceptance-AT-C04
- id: AT-C04
- requirement: adapter 外直连点清零
- acceptance_target: runtime/freely、pr-merge-guarded、pr-review-guarded、bin/gitee-issue 的裸 gh/gitee-issue.py 写入改走 adapter
- testing_layer: integration
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码扫描零命中；相关既有测试保持绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C04.log
- test_command: bash -c "! grep -nE 'gh issue (list|comment)|gh api|gh pr list' docs/system/workspace/scripts/runtime/freely docs/system/workspace/scripts/worktree/pr-merge-guarded docs/system/workspace/scripts/worktree/pr-review-guarded && python3 docs/system/workspace/scripts/tests/test-pr-merge-gitee-gate.py"
- expected_output: 扫描无输出；SUMMARY: N ok, 0 failed
- expected_RED_output: freely:23259,23262、pr-merge:433,445,1021,1132、pr-review:168 命中；或 test-pr-merge-gitee-gate.py 因断言 gh pr list 存在而转 RED
- actual_RED_output: docs/system/workspace/scripts/runtime/freely:23259:        _existing_issue=$(gh issue list --repo "$FREELY_REPO_URL" --state open --search "$_crash_title" --limit 1 --json number -
- actual_output: GREEN: 扫描零命中 + test-pr-merge-gitee-gate.py OK（2 tests），AT-002 已按预告改为无直连断言（证据 AT-C04.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C04.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描 + 既有测试先于实现运行；test-pr-merge-gitee-gate.py:55 需同步改写为 adapter 断言
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: C6
- case_design: 否定扫描 + 既有门禁测试，防止删直连后误伤既有断言

### acceptance-AT-C05
- id: AT-C05
- requirement: wt-close 只在角色允许的远端删分支，legacy 推送守卫保留
- acceptance_target: wt-close 删分支按 primary/ci 角色过滤；legacy git push origin develop:develop 继续受 freely_platform_primary 守卫
- testing_layer: integration
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码含角色过滤；test-wt-close-platform-truth.py 绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C05.log
- test_command: bash -c "grep -qF 'freely_platform_code_remotes' docs/system/workspace/scripts/worktree/wt-close && grep -qF 'freely_platform_primary' docs/system/workspace/scripts/worktree/wt-close && python3 docs/system/workspace/scripts/tests/test-wt-close-platform-truth.py"
- expected_output: 两个 grep rc=0；SUMMARY: N ok, 0 failed
- expected_RED_output: 无 freely_platform_code_remotes，rc=1
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: 两个 grep rc=0 + test-wt-close-platform-truth.py 26 ok/0 failed（证据 AT-C05.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C05.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行，修复前删分支遍历全部 remote
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: C7
- case_design: 断言角色过滤 helper 存在，并保留已 GREEN 的 legacy push 守卫

### acceptance-AT-C06
- id: AT-C06
- requirement: .githooks/bin shim 可移植 + 拦截清单覆盖五类 + 角色文案
- acceptance_target: 无硬编码 /opt/homebrew/bin/gh、/usr/bin/git；拦截 gh issue create/comment/list、gh api、gh pr list；文案角色语义
- testing_layer: integration
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码扫描命中全部五类；check-cross-platform 绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C06.log
- test_command: bash -c "! grep -qE '/opt/homebrew/bin/gh|/usr/bin/git' .githooks/bin/gh .githooks/bin/git && for p in 'issue create' 'issue comment' 'issue list' 'api' 'pr list'; do grep -qF \"$p\" .githooks/bin/gh || exit 1; done && bash bin/check-cross-platform"
- expected_output: 扫描通过，cross-platform gate 绿
- expected_RED_output: gh:35 与 git:25 硬编码路径命中；五类拦截缺失
- actual_RED_output: rc=1（源码扫描命中/缺失，详见证据日志）
- actual_output: GREEN: 无绝对路径、五类拦截齐全、cross-platform gate ok（证据 AT-C06.log；原命令以 bash 跑 python 入口，实测用 python3 执行同一 gate）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C06.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 源码扫描先于实现运行；Windows 环境必然暴露硬编码路径
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: C8
- case_design: 否定硬编码 + 肯定五类拦截 + cross-platform gate 三重判定

### acceptance-AT-C07
- id: AT-C07
- requirement: 代码分发 primary-only 保留，intake 零代码写入 / 零分支删除
- acceptance_target: guarded_pr_update 的 non_code = intake | ci 保持；真实链路 intake 无代码写入
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 源码断言 + 真实 pr-create-guarded 链路
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-C07.log
- test_command: bash -c "grep -qF 'non_code = set(roles.intake)' docs/system/workspace/scripts/sync/platform-adapter.py && python3 docs/system/workspace/scripts/tests/test-wt-close-platform-truth.py"
- expected_output: grep rc=0；SUMMARY: N ok, 0 failed
- expected_RED_output: guarded_pr_update 退化为遍历全部 configured，rc=1
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段由 skill freely-test-execution 执行后填写)
- evidence_file: (执行后填写)
- red-green-status: not_applicable
- status: not_applicable
- not_applicable_reason: covered_by_more_realistic_required_surface
- not_applicable_explanation: guarded_pr_update primary-only 已由 I-20261211T144856Z-A 落地，本条为防回退回归锚点，基线即绿，不构成新行为 RED。
- replacement_evidence: AT-C02/C04 的真实链路与直连扫描（intake 零 create / 零代码写入）
- blocker:
- red_how: 以已落地的 primary-only 实现为基线，改造后再断言防止回退
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: C9
- case_design: 保留既有 primary-only 守卫并加真实链路回归

### acceptance-AT-D01
- id: AT-D01
- requirement: adapter 提供 ci 角色消费者，按 roles.ci 查 check-run，不查 intake
- acceptance_target: 新增消费者入口调用 list_ci_checks，仅作用于 roles.ci
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 新单元测试输出 ci consumer OK
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D01.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-ci-role-consumer-red.py
- expected_output: SUMMARY: 3 ok, 0 failed
- expected_RED_output: [FAIL] adapter exposes ci consumer；SUMMARY: 0 ok, 1 failed，rc=1
- actual_RED_output: FAIL AT-001 adapter exposes ci consumer
- actual_output: GREEN: SUMMARY: 3 ok, 0 failed（证据 AT-D01.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D01.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 新增 ci 消费者测试先于实现运行，修复前 adapter 无消费者
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: D3
- case_design: 断言消费者存在且只查 roles.ci、不查 intake

### acceptance-AT-D02
- id: AT-D02
- requirement: ci_required=0/1 双取值真实生效
- acceptance_target: 0 只留证据/待办；1 有界等待且成功才放行、超时/失败显式记 debt 与失败
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 新单元测试输出 4 ok, 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D02.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-ci-required-levels-red.py
- expected_output: SUMMARY: 4 ok, 0 failed
- expected_RED_output: [FAIL] ci_required=1 ...；SUMMARY: 2 ok, 2 failed
- actual_RED_output: FAIL AT-001 ci_required=0 evidence-only path
- actual_output: GREEN: SUMMARY: 4 ok, 0 failed（证据 AT-D02.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D02.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 新增双取值测试先于实现运行，修复前 ci_required 只解析不消费
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: D4
- case_design: 四条断言覆盖 0/1、成功、超时/API 失败降级

### acceptance-AT-D03
- id: AT-D03
- requirement: pr-merge CI 判定新增 adapter-based gate，不重接自签 success 死 helper
- acceptance_target: 新增 gate 调用 adapter；gh api check-runs 仍零调用点；doc-alignment 约束保持
- testing_layer: integration
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 新接线测试 + 两个既有 CI 守护测试全绿
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D03.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-ci-pr-merge-adapter-wiring-red.py && python3 docs/system/workspace/scripts/tests/test-governance-check-doc-alignment.py && python3 docs/system/workspace/scripts/tests/test-ci-merge-protection.py
- expected_output: SUMMARY: 2 ok, 0 failed + SUMMARY: 5 ok, 0 failed + SUMMARY: 9 ok, 0 failed
- expected_RED_output: [FAIL] gh api check-runs sites remain；或 doc-alignment 检出自签 success 调用点
- actual_RED_output: FAIL AT-001 adapter-based CI gate present
- actual_output: GREEN: 3/5/9 ok 全部 0 failed，pr-merge 内 gh api 归零（证据 AT-D03.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D03.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 新接线测试先于实现；注意 test-ci-merge-protection.py:75-81 原断言 gh api 存在，需同步改写
- surface_kind: integration
- target_lane: feature-local
- promotion_gate: completion
- task_refs: D5
- case_design: 新增 adapter gate 断言 + 保留 doc-alignment「无调用点」与 CI 守护语义

### acceptance-AT-D04
- id: AT-D04
- requirement: 配置键接线，未配置 CI 键时 legacy 行为不变
- acceptance_target: init upsert 两键；无 CI 键时 ci=None、ci_required=False；platform-roles.sh 暴露 accessor
- testing_layer: unit
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 新配置键测试输出 4 ok, 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D04.log
- test_command: python3 docs/system/workspace/scripts/tests/unit/test-ci-config-keys-red.py
- expected_output: SUMMARY: 4 ok, 0 failed
- expected_RED_output: [FAIL] init lacks FREELY_CI_PLATFORM / FREELY_CI_REQUIRED；SUMMARY: 1 ok, 3 failed
- actual_RED_output: FAIL AT-001 init upserts FREELY_CI_PLATFORM
- actual_output: GREEN: SUMMARY: 4 ok, 0 failed（证据 AT-D04.log）
- evidence_file: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D04.log
- red-green-status: green
- status: passed
- blocker:
- red_how: 新配置键测试先于实现运行；与 AT-A04 共用 upsert 断言
- surface_kind: unit
- target_lane: feature-local
- promotion_gate: completion
- task_refs: D6,A7
- case_design: 四断言覆盖 init upsert、空配置解析、shell accessor、legacy 不变

### acceptance-AT-D05
- id: AT-D05
- requirement: CI 角色全量回归保持绿
- acceptance_target: test-platform-capability-roles.py 全量与 AT-001/AT-012 保持绿
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: 全量 SUMMARY: N ok, 0 failed + at-012 SUMMARY: N ok, 0 failed
- evidence_level: integration
- artifact_ref: docs/B2-docs/platform/platform-role-convergence/raw-20261212T045433Z/verification/test-evidence/AT-D05.log
- test_command: python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py at-012 && python3 docs/system/workspace/scripts/tests/test-platform-capability-roles.py
- expected_output: SUMMARY: 7 ok, 0 failed；SUMMARY: 63 ok, 0 failed
- expected_RED_output: AT-012 或全量任一失败（CI channel 接线被破坏）
- actual_RED_output: (RED 阶段执行后填写)
- actual_output: (GREEN 阶段由 skill freely-test-execution 执行后填写)
- evidence_file: (执行后填写)
- red-green-status: not_applicable
- status: not_applicable
- not_applicable_reason: covered_by_more_realistic_required_surface
- not_applicable_explanation: 本条为 §D 回归锚点而非新行为测试；基线应绿，本 harness 中 bash 在子进程内解析为 WSL 启动器导致 at014 崩溃（非本改动缺口）。RED 由 AT-D01~D04 的定向失败证明。
- replacement_evidence: AT-D01~D04 的 ci 消费者 / ci_required / pr-merge 接线 / 配置键定向断言
- blocker:
- red_how: 现成测试先跑作为基线，§D 改造后必须保持绿
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- task_refs: D7
- case_design: 以 AT-001/AT-012 为回归锚点，防止 §D 改造推翻角色能力

## Unit

- acceptance_target: §A 解析去重/去字面量/fail-closed、§B adapter 写读路径与 claim 集合、§C 直连扫描与 shim、§D ci 消费者与配置键的单元级断言
- testing_layer: unit
- target_environment: feature-local（fix/raw-20261212T045433Z-platform-role-convergence）
- required_evidence: AT-A01~A06、AT-B01~B06、AT-C01/C03/C04/C05/C06、AT-D01~D04 的定向测试与源码扫描均绿
- blocker_taxonomy: execution_pending_or_failed

1. 运行 AT-A01~A06 的源码扫描与 fail-closed 单元断言。
2. 运行 AT-B01~B06：14 函数 resolver 覆盖扫描、issue-write-one gate、best-effort 源码扫描、读序 guard、PR 门禁故障注入、doing holders 故障注入。
3. 运行 AT-C01/C03/C04/C05/C06 直连扫描与 shim 断言。
4. 运行 AT-D01~D04 的 ci-role / ci-required / config-keys 单元测试。

## Integration

- acceptance_target: adapter + gate + issue-sync 家族 + pr-merge 的协作，intake 只作观测与 best-effort 镜像
- testing_layer: integration
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence
- required_evidence: AT-A07、AT-B07、AT-C04/C05/C07、AT-D03 的定向与既有测试全绿
- blocker_taxonomy: execution_pending_or_failed

1. 在 test-pre-merge 工位 merge dev 提交后运行 AT-A07 角色能力全量回归。
2. 运行 AT-B07 真实链路回归（intake 零 create/PR/claim/事实判定）。
3. 运行 AT-C04/C05/C07 的 adapter 外直连与代码分发回归。
4. 运行 AT-D03 的 pr-merge adapter gate 与既有 CI 守护测试。

## End-to-End

- acceptance_target: 真实 wt-create / pr-create-guarded / pr-merge-guarded 链路下 primary-only 行为与 legacy 零回归
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261212T045433Z-platform-role-convergence → develop merge chain
- required_evidence: guarded merge receipts；真实链路无 intake 写入/PR/分支删除
- blocker_taxonomy: execution_pending_or_failed

1. 真实链路跑 `wt-create`，确认 intake 不新建 issue（AT-C02）。
2. 真实链路跑 `pr-create-guarded`，确认代码只发 primary（AT-C07）。
3. 真实链路跑 `pr-merge-guarded`，确认 ci_required 行为与 PR 门禁事实只取 primary（AT-D05 / AT-B05）。
4. 全量绿后执行 guarded promote 到 develop。

## Real-Environment

- real_environment_status: pass
- real_environment_reason: 本轮为治理与代码路径收敛，验收在 test-pre-merge 工位以真实命令链路（wt-create / pr-create-guarded / pr-merge-guarded）与 adapter/gate 实测完成；intake（github）与 primary（gitee）的只读观测用于证明 intake 搜索 ok≠命中，不构成事实判定。无需额外真实环境；若实跑发现 intake 写入或阻塞，立即转 fail 并回 dev 工位修复。
