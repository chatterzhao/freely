---
candidate_id: C-20261207T095011Z-A
status: promoted
source_raw: raw-20261207T095011Z
created_at: 2026-12-07
milestone: M-20261207T095011Z-A
---

## C-20261207T095011Z-A: 裸 bash subprocess 统一走 windows_test_support

- candidate_format_version: v2
- title: 消除测试中裸 bash 调用导致的 WSL 启动器误命中，并加 CI 源码守卫
- status: promoted
- design_verdict: 设计完整
- anchor_refs: test-wt-create-claim-exit.py:108（裸 subprocess.run(["bash",...])）；windows_test_support.py:17-60（bash()/bash_args()）；bin/test-all CORE/CI_CORE
- decision_reason: PATH 前置在 Windows 无效（System32 先于 PATH 解析）；必须让每个调用点传 Git Bash 全路径。
- acceptance_criteria:
  - 所有测试裸 `subprocess.run(["bash"...])` 改为 `wbs.bash_args()` 或 `[wbs.bash(), ...]`
  - 新增 `test-no-bare-bash-subprocess.py` 源码守卫，注册进 CORE + CI_CORE
  - `test-wt-create-claim-exit.py` 3 项断言全绿
  - 不降低任何既有断言
- promotion_gate: 所有裸调用归零；守卫可捕获回归；既有测试无新增失败
- promoted_issue_id: I-20261207T095011Z-A
- promoted_issue_path: docs/B2-docs/platform/windows-test-lane/raw-20261207T095011Z/issues/I-20261207T095011Z-A.md
- milestone: M-20261207T095011Z-A
