# PRD: task-source-scan 入口复用依赖预检

- issue_id: I-20261210T111822Z-A
- milestone: M-20261210T111822Z-A
- 来源：raw-20261210T111822Z（Gitee IL1YH8 / GitHub #5300）

## Goal

让 `freely task-source-scan` 在干净 Python 环境（缺 PyYAML/a2a-sdk）下不再抛出原始 `ModuleNotFoundError` traceback，而是复用仓库已有的 `check_python_deps` 预检，给出可执行的安装指引并以非零码 fail-fast；`--json` 模式保持机器可读。

## 现状与证据

- `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:30` 顶层裸 `import yaml`。
- 实测（干净 venv，无 PyYAML）：`./bin/freely task-source-scan --project "$PWD"` 输出 `Traceback ... ModuleNotFoundError: No module named 'yaml'`，rc=1。
- `docs/system/workspace/scripts/commands/check_python_deps.py` 已提供 `check()` → `{declared, missing, ok}`；`requirements.txt` 已声明依赖。

## 实现方案

1. 新增 `docs/system/workspace/scripts/runtime/task_scan_preflight.py`：封装 `check_python_deps.check()`，提供 `preflight()` 与 CLI。
   - 依赖齐备：`{"ok": true, "missing": [], "install_hint": ...}`。
   - 依赖缺失：`{"ok": false, "missing": [{package, module}], "install_hint": "python3 -m pip install -r requirements.txt", "error": ...}`。
   - 普通模式把错误与安装指引写 stderr；`--json` 模式把结构化结果写 stdout。
2. 在 `docs/system/workspace/scripts/runtime/freely` 的 `cmd_task_source_scan` 中，启动扫描脚本前调用该预检；失败时按模式输出并以非零码返回，不执行扫描、不写 latest.json。
3. 依赖齐备时原有扫描流程零改动。

## 验收（Dev-Loop Handoff）

- E2E：干净 venv 下普通模式输出安装指引、无 `Traceback`、非零退出。
- E2E：干净 venv 下 `--json` 模式输出含 `missing` 与 `install_hint` 的 JSON。
- 集成/回归：依赖齐备环境与改动前行为一致，scan 正常生成 latest.json。
- 单元：`preflight()` 在依赖齐备/缺失两种状态下返回结构正确。
- 全部测试 RED→GREEN；通过 `freely check-cross-platform`。

## 非目标

- 不改 requirements.txt / check_python_deps.py 契约。
- 不改 init/doctor 的既有预检。
- 不在 task-lifecycle-scan.py 内复制预检逻辑。
