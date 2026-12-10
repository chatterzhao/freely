---
issue_id: I-20261210T111822Z-A
issue_path: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/issues/I-20261210T111822Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T111822Z-A
- issue_path: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/issues/I-20261210T111822Z-A.md

## Implementation Decision Note

- decision: 新增薄封装 `task_scan_preflight.py` 复用 `check_python_deps.check()`，并在 `cmd_task_source_scan` 启动扫描脚本前调用；缺失依赖时 fail-fast（普通模式输出安装指引，--json 输出结构化错误）。
- why_this: 依赖清单与预检逻辑的唯一真源已在 requirements.txt + check_python_deps.py；scan 入口的唯一缺口是未调用它。薄封装让 bash 侧保持简单、让两种输出形态可测，且不复制任何依赖判断逻辑。
- alternatives_considered: 在 task-lifecycle-scan.py 顶层 try/except ImportError（复制逻辑，否决）；只写文档要求用户先 doctor（非 fail-fast，否决）。
- boundary_non_goals: 不修改 requirements.txt / check_python_deps.py 契约；不改 init/doctor 预检；不为通过测试放宽门禁；不在扫描失败时写半成品 latest.json。
- residual_risk: runtime 单体脚本（~20K 行）新增约 10 行调用；通过独立 helper 把可测逻辑移出单体，风险可控。干净环境验证依赖临时 venv，GREEN 阶段需在 test-pre-merge 工位重跑。
