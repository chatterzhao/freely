# Tasks: I-20261210T111822Z-A

- issue_id: I-20261210T111822Z-A
- owner_issue: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/issues/I-20261210T111822Z-A.md

- [x] A1 阅读 raw issue 与 B1/B2 文档，确认边界（复用 check_python_deps，不复制逻辑）
- [x] A2 RED：干净 venv 中执行 scan，复现原始 traceback，记录到 test-evidence/ACCEPTANCE.md
- [x] A3 实现 task_scan_preflight.py（preflight() + 普通/JSON CLI）
- [x] A4 在 cmd_task_source_scan 启动扫描脚本前接入预检，失败时按模式输出并非零退出
- [x] A5 单元/集成验证：preflight() 两种状态；失败不写 latest.json
- [x] A6 GREEN：AT-001/AT-002/AT-003 全绿，记录实际输出
- [x] A7 cross-platform gate + 写入 code-review / Implementation Decision Note
- [x] A8 pr-create-guarded + pr-review-guarded 完成（Gitee #324 / GitHub #5313，review verdict=pass）；pr-merge-guarded / wt-close 由主管收口
