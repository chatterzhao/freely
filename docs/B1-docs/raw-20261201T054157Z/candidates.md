---
candidate_id: C-20261201T054157Z-A
status: promoted
source_raw: raw-20261201T054157Z
created_at: 2026-12-01
milestone: M-20261201T054157Z-A
---

## C-20261201T054157Z-A: Windows 测试车道的路径/编码/执行契约与 fcntl 可移植

- candidate_format_version: v2
- title: 测试→bash 子进程边界（路径表示 / 解码 / 执行方式）无 Windows 契约，且 db-manager 无条件依赖 fcntl
- milestone: M-20261201T054157Z-A
- status: promoted
- design_verdict: 设计不完整
- anchor_refs:
  - docs/system/workspace/scripts/runtime/utf8-env.sh「Source this before the first python3 invocation in bin/ entrypoints.」
  - docs/system/workspace/scripts/tests/test-ci-machine-independence.py「a machine without cline makes `bin/test-all --ci` permanently red, which blocks `freely test-gate run` and therefore every issue closeout.」
  - bin/test-gate（rc≠0 → status=failed）；docs/system/workspace/scripts/quality/test-evidence.py（validate 要求 completed + exit 0）
  - docs/system/workspace/scripts/runtime/freely_db_manager.py:15「import fcntl」
  - 真机失败日志：docs/B1-docs/raw-20261201T054157Z/evidence/test-all-ci-windows.log（32 failed 的按用例摘要）
- decision_reason: 五类失败同源于测试→bash 边界没有跨平台契约；逐用例修补会在新测试上复发（#4307 已判过“机器差异导致 test-all 永久红”是 bug）。产品 db-manager 的 fcntl 是 Windows 用户真实会踩的可移植缺口，且由同一套件暴露，随本 candidate 一并修复。
- next_action: 已 promoted 为 I-20261201T054157Z-A；B2 物化 pre-tests（端到端优先：真实 test-all --ci rc=0；再集成/单元对照），随后 RED（真实复现 32→逐类收敛）→ dev → test station 全绿。
- revisit_trigger: 出现新的“测试只在某平台失败且被人工放行”案例；或 fcntl 锁在 Windows 真机并发场景出现数据竞争证据。
- acceptance_criteria:
  - Windows test-pre-merge station 上 `bin/test-all --ci` rc=0，且 `[test-all] verified subset: 69 tests`、SUMMARY 必须为 `69 ok, 0 failed, known-broken=598`（本机实测基线）；CI_CORE 用例名单与本 raw 基线（69 个）逐一相同，不允许删除/移出用例来变绿。
  - `freely test-gate run --worktree <station> --command "bin/test-all --ci"` 记录 TEST_STATUS=completed / TEST_EXIT_CODE=0，且证据文件的 sha256 与 sHA 绑定 test station HEAD。
  - 平台确实不支持的用例只能以显式 SKIP + 原因出现，SKIP 清单写入本 I-issue 证据文档；不得删除用例、不得放宽任何断言、不得把失败翻译成跳过；`test-concurrency-singletons.py:71` 的 `fcntl.flock` 文本锚点保持不变。
  - 所有“测试→bash”调用统一经共享支撑模块：目标脚本一律 `bash <posix-path>` 执行，路径用单一规范化函数（drive → `/c/...`），解码固定 UTF-8 + 宽松兜底；新增测试默认走该契约。
  - `bin/test-all` 与 `run-utf8-regression.sh` 在首个 python3 前 source `utf8-env.sh`，测试侧不再手写第二份 UTF-8 export。
  - `freely_db_manager.py` 与 `runtime/freely` 的锁：POSIX 保持 `fcntl.flock`，Windows 用 `msvcrt.locking`；两者都不可用时 fail-closed 抛错（不得静默降级为无锁）。
  - 修复前/后使用同一测试方法：修复前 32 failed（日志留档），修复后 0 failed；WSL/Linux 复跑同一套件 rc=0，证明无 POSIX 回退。
- promotion_gate: 独立 acceptance review 通过；RED 证据（修复前失败日志）与 GREEN 证据（test station rc=0 + test-gate 记录）齐备且可复跑。
- open_questions:
  - Windows 上 `msvcrt.locking` 的锁粒度是否满足 db-manager 的“单写者”语义（B2 结论：语义不等价时仍 fail-closed，不降级；GREEN 阶段以双启动实测验证）。
  - `test-ci-machine-independence.py` 的嵌套 test-all 在 Windows 上是否会因总时长超过 1200s 预算（B2 需实测并决定是否按用例数缩放）。
- acceptance_reviews:
  - reviewer: general-purpose subagent
    mode: subagent
    summary: 首轮 fail。必须修复：(1) 验收未钉住 passed=69/failed=0 与 CI_CORE 名单，存在“删用例变绿”漏洞；(2) fcntl 双后端都不可用时静默降级无锁，与本 issue 的“不得把环境失败翻译成通过”冲突，应 fail-closed；(3) §0 漏记 test-concurrency-singletons.py:71 的 `fcntl.flock` 静态锚点；(4) raw body 缺 fcntl 根因/验收且“约 17 failed”与 32 不符；(5) 验收要求“SKIP 在 SUMMARY 计数”，但 bin/test-all SUMMARY 无该字段；(6) acceptance_reviews 为 pending 却已 promoted；(7) 关键词广搜漏 run-utf8-regression.sh 第二 UTF-8 owner。以上已在 brainstorms/candidates/raw body 修正，待复核。
    verdict: fail
  - reviewer: general-purpose subagent
    mode: subagent
    summary: 次轮复核。7 项 must-fix 中 5 项已解决；另 2 项仅半解（fcntl、SKIP）并新增 2 处冲突，合计 4 项待改，均已修正：(1) prd D4 与 B2 实施调研仍写“双后端缺失降级 warning”，改为 fail-closed；(2) B2 实施调研仍写“SKIP 计入 SUMMARY”，改为显式 SKIP 清单 + verified subset/known-broken 计数钉住；(3) helper 命名在 prd/I-issue 为 test_windows_support.py（会使 known-broken 598→599），统一为 windows_test_support.py；(4) promoted_issue_path 占位符已填真实路径。另修正 run-utf8-regression.sh 行号 5-6 与 RED 证据归属（定向 3 例 log vs 全量 SUMMARY 来自 B1 evidence）。
    verdict: fail
  - reviewer: general-purpose subagent
    mode: subagent
    summary: 三轮定稿复核：逐项确认上述 4 处冲突已消除，验收文本与 bin/test-all 实际输出格式一致（verified subset 69 / SUMMARY 69 ok, 0 failed, known-broken=598），无删用例/放宽断言/静默降级路径，同意进入 RED→dev。
    verdict: pass
- promoted_issue_id: I-20261201T054157Z-A
- promoted_issue_path: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/issues/I-20261201T054157Z-A.md
- session_refs:
  - tool: qoder
  - session_id: unavailable://qoder-session-not-exposed
  - jsonl_path: unavailable://qoder-session-not-exposed
  - role: worker
