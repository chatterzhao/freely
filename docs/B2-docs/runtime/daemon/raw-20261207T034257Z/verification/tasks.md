# Tasks: I-20261207T034257Z-A

- issue_id: I-20261207T034257Z-A
- owner: dev-loop

- [x] T1 新增回归测试 `docs/system/workspace/scripts/tests/test-daemon-stop-candidates-unbound.sh`，先在未修复代码上跑 RED（命中 `watchdog_candidates: unbound variable`）
- [x] T2 初始化 `stop_project_runtime` 的 `supervisor_candidates` / `watchdog_candidates` / `dispatcher_candidates` 为空串；并对 `AGENT_AI_TOOL` 引用加 `:-` 默认（否则其后的 agent-table fallback 在 set -u 下不可达）
- [x] T3 跑 GREEN：回归测试输出 `OK: daemon stop exited without unbound variable`
- [x] T4 test-pre-merge 工位跑 pre-tests（AT-001）并回写证据
