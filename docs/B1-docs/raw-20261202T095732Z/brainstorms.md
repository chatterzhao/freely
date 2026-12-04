# Brainstorms — raw-20261202T095732Z

## 0. 设计意图审计（先于方案）

- 外部锚点（原文）: `docs/system/workspace/scripts/runtime/freely_lock.py:3-5`「POSIX uses fcntl.flock; Windows uses msvcrt.locking. When neither exists the lock fails closed with RuntimeError rather than silently running lock-free.」；`docs/CONSTITUTION.md:347`「Freely 自身开发不得绕开意图/宪法/法律/skills 的治理链。」；`docs/system/workspace/scripts/tests/test-ci-machine-independence.py` 的 S8/S9 断言要求「CI_CORE keeps the contract test」「AT wired into both CORE and CI_CORE」。
- 判定：实现不完整——跨平台边界已有运行时修复（PYTHONPATH 分隔符、/tmp 模板、freely_lock、posix_path），但没有任何机器可读的静态门禁在 commit/PR 阶段阻止反模式回归。
- 冲突：无。新增检查不删断言、不改 CI_CORE、不放宽现有门禁。
- 影响面：新增一个只读静态检查脚本与挂载点；不改运行时语义、不改测试判据。

## 根因

060341Z/054157Z 连续暴露同一类 Windows-only 失败：mktemp 继承 `D:\Temp` 后被 safe-delete 拒绝、native python 读不了 MSYS 路径、PYTHONPATH 用冒号拼接、`fcntl` 在 Windows 不可导入、`os.kill(pid,0)` 误判 MSYS pid、直接执行 `.sh` 触发 WinError 193、子进程输出 GBK 解码。每次都靠全量 test-gate 事后发现，反馈周期以小时计。

## 方案

- A（采用）：新增静态门禁脚本 `docs/system/workspace/scripts/quality/cross-platform-gate.py`，扫描已确认的反模式，输出文件:行号 + 正确写法；挂到 pre-commit 与 CI（作为独立 lane，不进入 CI_CORE）。
- B（否决）：把规则写进 review checklist 靠人看——不可机检、必然回归。
- C（否决）：把规则塞进 `bin/test-all` 的 CI_CORE——改变 69 个成员名单，违反 S8；且静态规则不需要跑全量测试。

## 决策

采用 A；规则必须「按 OS 分支的才报，单一契约不报」，避免误伤合规实现。CI_CORE 名单与断言强度不变。
