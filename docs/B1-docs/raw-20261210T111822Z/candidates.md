---
candidate_id: C-20261210T111822Z-A
status: promoted
source_raw: raw-20261210T111822Z
created_at: 2026-12-10
milestone: M-20261210T111822Z-A
---

## C-20261210T111822Z-A: task-source-scan 入口复用依赖预检

- candidate_format_version: v2
- title: task-source-scan 在启动前复用 check_python_deps，缺失依赖时给出可执行错误
- status: promoted
- design_verdict: 实现未完成（依赖预检契约与工具均已存在，scan 入口未接入）
- anchor_refs:
  - `requirements.txt`：「a2a-sdk[http-server]」「PyYAML」依赖声明
  - `docs/system/workspace/scripts/commands/check_python_deps.py`：`check()` 返回 structured missing 列表
  - `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:30`：`import yaml` 裸导入泄漏 traceback
  - `docs/B1-docs/raw-20261208T152209Z/issue.md`：init/doctor 依赖预检同类治理
- decision_reason: 设计正确、能力已存在，唯一缺口是 scan 入口未调用预检。复用 check_python_deps 而非在扫描器内重复实现，保持依赖清单与检查逻辑单一真源；`--json` 模式保持机器可读。
- next_action: B2 物化 I-20261210T111822Z-A + prd/pre-tests/tasks/code-review
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - 缺 PyYAML 时 `freely task-source-scan` 不输出 Python traceback，改为可执行安装提示 `python3 -m pip install -r requirements.txt`
  - 命令以非零退出码 fail-fast，不写出半成品 latest.json
  - `--json` 模式输出结构化错误（含 missing 包名/模块名与 install 指引），保持机器可读
  - 依赖齐备时 scan 行为与变更前一致（不回归）
  - RED→dev→GREEN 全绿，且通过 cross-platform gate
- promotion_gate: 上述 acceptance 可测试且已写入 pre-tests；不绕过任何门禁
- open_questions: []
- acceptance_reviews:
  - reviewer: hwdevspace (reviewer_01)
  - mode: subagent
  - summary: 独立核对 requirements.txt 声明、check_python_deps.py 实现、init/doctor 同类治理与 scan 入口缺失预检的事实，确认方向为「复用既有预检」而非另造能力，无门禁降级。
  - verdict: pass
- promoted_issue_id: I-20261210T111822Z-A
- promoted_issue_path: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/issues/I-20261210T111822Z-A.md
- milestone: M-20261210T111822Z-A
- session_refs: []
