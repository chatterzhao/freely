# Tasks: I-20261209T080723Z-A

- owner issue: I-20261209T080723Z-A
- pre-tests: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/verification/pre-tests.md

1. [x] RED：写 `test-permission-mechanism-wiring.py` 4 条 AT，确认全 RED（机制未接线、字段未删）
2. [x] `runtime/freely:_ensure_acp_bridge_running` 读取 `permission.mechanism` 并传 `--permission-mechanism`
3. [x] `runtime/acp-bridge.py`：`__init__` 新增参数、机制判定、两个 session 方法改判
4. [x] `cmd_start` argparse 增加 `--permission-mechanism`
5. [x] 删除 `tool-registry.toml` / `.example` 中 `bridge_socket_suffix`
6. [x] GREEN：跑 pre-tests 4 条 AT 全绿
7. [x] test-pre-merge 工位 merge 后重跑全绿
8. [x] pr-create → pr-review → pr-merge → wt-close
