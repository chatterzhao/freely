# Implementation Decision Note
- issue_id: I-20261201T054157Z-A
- decision: 采用 Option C——单一 UTF-8 owner + 共享测试支撑模块（`windows_test_support.py`）+ 逐类迁移失败调用点 + 跨平台锁（POSIX `fcntl.flock` / Windows `msvcrt.locking`，双缺失 fail-closed）
- why_this: 32 个失败同源于“测试→bash 边界无跨平台契约”（路径表示、执行方式、解码、清理、引用、序列化），逐用例补丁会在每个新测试上复发；产品侧 `fcntl` 无条件 import 是 Windows 用户真实可踩的缺陷，且由同一套件暴露。共享契约 + 一次修对，才能让 `bin/test-all --ci` 在新测试上保持绿。
- alternatives_considered: A 逐用例补丁（复发风险高，且 32 个修完仍无契约）；B 只在 Windows 跳过（把平台失败翻译成通过，违反 test-gate 契约与 #4307 判据）；D test-all 在 Windows 标记 not executed（同上，拒绝）。
- boundary_non_goals: 不修改 test-gate 判据；不删除/移出 CI_CORE 用例；不放宽任何断言；不改测试语义（只改调用与宿主缺陷）；不夹带 R2（平台配置漂移）与 R3（issue-sync MSYS 读 frontmatter），二者已另立 raw。
- residual_risk: ①`msvcrt.locking` 锁粒度与 POSIX flock 不完全等价（仅进程级字节区间锁），以“单写者 + 显式失败”语义验证，GREEN 阶段在 Windows 并发场景复跑；②`test-ci-machine-independence.py` 嵌套 test-all 在 Windows 可能超 1200s 预算，超时则按实测调整该用例自身预算（不放宽被测断言）；③WSL 复跑受 /mnt/d 性能影响，必要时分段执行并留档。
- verification: AT-001 station `bin/test-all --ci` rc=0 且 `verified subset: 69 tests`、`69 ok / 0 failed / known-broken=598`；AT-002 helper self-check；AT-003 UTF-8 owner 唯一；AT-004 lock 可导入 + 锚点保留 + fail-closed；AT-005 test-gate completed/exit 0/sha256=HEAD；AT-006 WSL rc=0。
- self_bootstrap_findings: 本轮吃狗粮已另立 R2（raw-20261201T061313Z：平台配置漂移与单平台静默收口）与 R3（raw-20261201T061214Z：issue-sync 在 MSYS 路径下读不到 frontmatter，导致 GitHub 副本被跳过）；两条均已按 feedback 流程创建，不并入本 issue。
