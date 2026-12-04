# Pre-Tests — I-20261202T095732Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 静态门禁识别六类已确认反模式，输出文件:行号与正确写法；退出码 1
- testing_layer: end-to-end
- target_environment: test-pre-merge-20261202T095732Z-cross-platform-gate
- test_command: bash tests/test-cross-platform-gate.sh
- expected_output: "SUMMARY: 12 ok, 0 failed" 且每个规则给出 file:line，并含 fail-closed 与 rename 防绕过回归
- expected_RED_output: 门禁脚本不存在，命令 rc=127
- actual_RED_output: RED 阶段：脚本未实现，`python3 docs/system/workspace/scripts/quality/cross-platform-gate.py` 返回 No such file
- actual_output: "SUMMARY: 12 ok, 0 failed"（六类规则命中、行号存在、合规零误报、diff 失败 fail-closed rc=2、staged rename+modify 被抓）
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/cross-platform-compat/raw-20261202T095732Z/verification/test-evidence/AT-001-rules.log
- promotion_gate: develop_merge

### acceptance-2
- id: AT-002
- requirement: 对本分支变更路径零误报（`--changed-only` 模式）
- testing_layer: integration
- target_environment: 工位根目录
- test_command: python3 docs/system/workspace/scripts/quality/cross-platform-gate.py --project . --changed-only --base develop --json
- expected_output: "\"ok\": true" 且违规数为 0
- expected_RED_output: 变更文件被误报
- actual_RED_output: 全仓扫描暴露 4 处既有 mktemp/锁反模式，故收敛为 `--changed-only`，只拦新增/变更行
- actual_output: "{\"ok\": true, \"count\": 0, \"findings\": []}"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/cross-platform-compat/raw-20261202T095732Z/verification/test-evidence/AT-002-clean.log
- promotion_gate: develop_merge

### acceptance-3
- id: AT-003
- requirement: 门禁挂到 pre-commit、CI（PR verify）独立 lane，且 CI_CORE 仍为 69 个成员
- testing_layer: integration
- target_environment: 工位根目录
- test_command: bash bin/test-all --ci
- expected_output: "SUMMARY: 69 ok, 0 failed"
- expected_RED_output: CI_CORE 名单被改动或门禁未挂载
- actual_RED_output: 门禁未挂载时 CI_CORE 名单/挂载点无证据；本轮以真实全量 test-gate 证据替代
- actual_output: "SUMMARY: 69 ok, 0 failed"（bin/test-all --ci 真实 rc=0，test-gate.env TEST_STATUS=completed / TEST_EXIT_CODE=0，证据 sha256 绑定工位 HEAD）
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/gate/cross-platform-compat/raw-20261202T095732Z/verification/test-evidence/AT-003-mount.log
- promotion_gate: develop_merge
