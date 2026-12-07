# Tasks: I-20261205T074157Z-A

- issue_id: I-20261205T074157Z-A
- owner: dev-loop

- [x] T1 新增 `test-issue-body-readability.py`（visible/roundtrip/legacy/reconcile 四 case），先跑 RED
- [x] T2 `issue_create_contract.py`：重写 `platform_body`（HTML 机读注释 + 可见正文精简）
- [x] T3 `issue_create_contract.py`：新增 `parse_machine_metadata`，收敛 `strip_machine_header`
- [x] T4 `platform-adapter.py::pull_raw_issue`：改用 `parse_machine_metadata`（新注释 + 旧 YAML 双格式）
- [x] T5 `raw_reconciliation.py::_body`：剥离机读注释与治理行，保证对账同源
- [x] T6 更新受影响既有测试（body-cap / issue-sync-modules / update-not-noop），新测试全绿
- [x] T7 在 test-pre-merge 工位跑相关测试并回写 pre-tests 证据
