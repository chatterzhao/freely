# Pre-Tests: task-source-scan 依赖预检
- issue_id: I-20261210T111822Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 干净环境缺 PyYAML 时，scan 普通模式 fail-fast 并给出可操作安装提示，不再泄漏 traceback
- acceptance_target: raw-20261210T111822Z 验收 1（不输出 traceback + 可执行安装提示 + 非零码）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T111822Z-scan-dep-preflight
- required_evidence: 命令 stdout+stderr 同时包含 install 提示且不含 Traceback，退出码非零
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/verification/test-evidence/ACCEPTANCE.md
- test_command: `cd <worktree> && rm -rf /tmp/freely-preflight-venv && python3 -m venv /tmp/freely-preflight-venv && PATH="/tmp/freely-preflight-venv/bin:$PATH" ./bin/freely task-source-scan --project "$PWD" 2>&1 | tee /tmp/at001.out; test ${PIPESTATUS[0]} -ne 0 && grep -q "python3 -m pip install -r requirements.txt" /tmp/at001.out && ! grep -q "Traceback" /tmp/at001.out`
- expected_output: 输出含 `[ERROR] task-source-scan: missing Python runtime dependencies` 与 `python3 -m pip install -r requirements.txt`；无 `Traceback`；命令整体返回 0（内部 scan 非零）
- expected_RED_output: `Traceback (most recent call last): ... ModuleNotFoundError: No module named 'yaml'`（改动前实测）
- actual_RED_output: 已复现：rc=1，输出含 `Traceback` 与 `ModuleNotFoundError: No module named 'yaml'`，无安装提示
- actual_output: rc=2；输出 `[ERROR] task-source-scan: missing Python runtime dependencies` / `- PyYAML (module: yaml)` / `Install with: python3 -m pip install -r requirements.txt`；无 `Traceback`
- evidence_file: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/verification/test-evidence/ACCEPTANCE.md
- red-green-status: green
- status: pass
- blocker: none
- red_how: fix 复现——用无 system-site-packages 的干净 venv 前置 PATH，执行真实 bin/freely 入口，观察原始 ModuleNotFoundError traceback（非 mock）

### acceptance-2
- id: AT-002
- requirement: `--json` 模式下依赖缺失输出结构化错误，保持机器可读
- acceptance_target: raw-20261210T111822Z 验收 2（JSON 含 missing 与 install_hint）
- testing_layer: integration
- target_environment: test-pre-merge-20261210T111822Z-scan-dep-preflight
- required_evidence: 输出可被 json.loads 解析，含 ok=false、missing 数组、install_hint 字段
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/verification/test-evidence/ACCEPTANCE.md
- test_command: `cd <worktree> && PATH="/tmp/freely-preflight-venv/bin:$PATH" ./bin/freely task-source-scan --project "$PWD" --json > /tmp/at002.out 2>/dev/null; test $? -ne 0 && python3 -c "import json; d=json.load(open('/tmp/at002.out')); assert d['ok'] is False and d['missing'] and 'install_hint' in d"`
- expected_output: 标准输出为单一 JSON 对象，含 `ok:false`、`missing`（含 PyYAML/yaml）、`install_hint`
- expected_RED_output: 改动前输出原始 traceback（stderr），stdout 无任何 JSON（不可解析）
- actual_RED_output: 已复现：stdout 空、stderr 为 Python traceback，json.loads 失败
- actual_output: rc=2；stdout JSON 可解析，`ok=false`、`missing=[{package: PyYAML, module: yaml}]`、`install_hint` 存在（dev banner 为 CLI 包装层 stderr，工具捕获时并入 stdout，解析从第 1 个 `{` 起）
- evidence_file: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/verification/test-evidence/ACCEPTANCE.md
- red-green-status: green
- status: pass
- blocker: none
- red_how: 同一干净 venv 加 `--json`，确认无结构化输出（原始 traceback），证明功能未实现

### acceptance-3
- id: AT-003
- requirement: 依赖齐备时 scan 行为不回归，仍正常生成 latest.json
- acceptance_target: raw-20261210T111822Z 验收 3（依赖齐备路径零改动）
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T111822Z-scan-dep-preflight
- required_evidence: 正常 python 环境下 scan rc=0 且 latest.json 存在并可解析
- evidence_level: real_env
- artifact_ref: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/verification/test-evidence/ACCEPTANCE.md
- test_command: `cd <worktree> && ./bin/freely task-source-scan --project "$PWD" --json > /tmp/at003.out 2>/dev/null && python3 -c "import json; d=json.load(open('/tmp/at003.out')); assert 'items' in d and 'generated_at' in d"`
- expected_output: rc=0，输出含 items/generated_at 的 JSON，行为与改动前一致
- expected_RED_output: 不适用（fix 的回归项，改动前即通过）
- actual_RED_output: 改动前已通过（正常依赖环境 scan 成功生成 latest.json）
- actual_output: rc=0；JSON 含 items（114 条）与 generated_at，行为与改动前一致
- evidence_file: docs/B2-docs/runtime/python-deps/raw-20261210T111822Z/verification/test-evidence/ACCEPTANCE.md
- red-green-status: green
- status: pass
- blocker: none
- red_how: 回归项，改动前即 pass；GREEN 阶段确认未引入回归

## Unit
- acceptance_target: `task_scan_preflight.preflight()` 在依赖齐备/缺失两种状态返回结构正确
- testing_layer: unit
- target_environment: feature worktree
- required_evidence: Python 单测断言 ok/missing/install_hint 字段与类型
- blocker_taxonomy: execution_pending_or_failed
1. 正常 python 下 `python3 -c "import sys; sys.path.insert(0,'docs/system/workspace/scripts/runtime'); import task_scan_preflight as t; d=t.preflight(); assert d['ok'] and d['missing']==[] and d['install_hint']"`
2. 干净 venv 下同一断言改为 `assert d['ok'] is False and any(m['module']=='yaml' for m in d['missing'])`

## Integration
- acceptance_target: cmd_task_source_scan 在调用扫描脚本前调用预检，失败时不写 latest.json
- testing_layer: integration
- target_environment: test-pre-merge-20261210T111822Z-scan-dep-preflight
- required_evidence: 干净 venv 场景 latest.json 的 mtime 未更新（未写半成品）
- blocker_taxonomy: execution_pending_or_failed
1. 记录 scan 前 `.freely/run/task-source-scan/latest.json` 的 mtime，干净 venv 执行 scan 后比对 mtime 未变
2. 断言命令 rc 非零且输出不含扫描器产物路径写入成功信息

## End-to-End
- acceptance_target: 真实 bin/freely 入口在干净环境与正常环境的行为差异
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261210T111822Z-scan-dep-preflight → develop merge chain
- required_evidence: AT-001/AT-003 双环境 GREEN + guarded merge receipts
- blocker_taxonomy: execution_pending_or_failed
1. 执行 AT-001（干净 venv 普通模式，无 traceback + 安装指引 + 非零码）
2. 执行 AT-002（干净 venv `--json` 模式，结构化 JSON）
3. 执行 AT-003（正常依赖环境 scan 回归通过）

## Real-Environment
- real_environment_status: pass
- real_environment_reason: 真实干净 venv（无 PyYAML）下 AT-001/AT-002 给出可执行提示与结构化 JSON 且无 traceback；正常依赖环境 AT-003 回归通过
