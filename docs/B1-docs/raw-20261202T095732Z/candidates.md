# Candidates — raw-20261202T095732Z

## C-20261202T095732Z-A

- source: docs/B1-docs/raw-20261202T095732Z/brainstorms.md
- promoted_issue_path: docs/B2-docs/gate/cross-platform-compat/raw-20261202T095732Z/issues/I-20261202T095732Z-A.md
- decision: accept
- design_verdict: 实现不完整（已有运行时修复，缺静态前置门禁）
- anchor_refs:
  - `docs/system/workspace/scripts/runtime/freely_lock.py:3-5`
  - `docs/system/workspace/scripts/tests/test-ci-machine-independence.py` S8/S9
- acceptance_criteria:
  1. 静态门禁能识别 mktemp/TMPDIR 盘符路径、PYTHONPATH 冒号拼接、fcntl 无 OS 分支、裸 os.kill 判 MSYS pid、subprocess 直接执行 .sh、解码缺 errors=replace 六类反模式，并给出文件与行号。
  2. 对已修好的合规写法（如 `freely_lock.py`、`bin/test-all`、`runtime/freely` 的 PYTHONPATH 分支）零误报。
  3. 门禁可独立执行，退出码 0/1 明确；CI_CORE 名单与计数不变（69）。
