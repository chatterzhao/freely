# Tasks: doing 认领按 session 判归属

- issue_id: I-20261209T060938Z-A

1. **T1 RED**：新增 `test-doing-release-session-gate.py`（mine 放行 / no-record block / foreign block / human-authorized takeover / reason-required block）；更新 `test-wt-create-doing-claim.py::test_release_removes_doing` 为先写 session 匹配记录。未改实现跑 → RED。
2. **T2 dev**：`platform-adapter.py` 增 `current_session()`、`takeover_local_ownership()`，重写 `release_doing`（归属门 + human_authorized），`doing-abandon` 分派重排，`release-doing` CLI 解析 `--human-authorized/--reason/--authorized-by`。
3. **T3 GREEN**：跑新测试 + 既有 doing/claim 测试全绿。
4. **T4**：登记新测试到 `bin/test-all` CORE/CI_CORE。

## 验证

见 `verification/pre-tests.md`。