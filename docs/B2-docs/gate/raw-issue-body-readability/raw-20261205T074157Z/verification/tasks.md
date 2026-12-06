# Tasks: I-20261205T074157Z-A

- issue_id: I-20261205T074157Z-A
- owner: dev-loop

- [ ] T1 新增 `test-issue-body-readability.py`（visible/roundtrip/legacy/reconcile 四 case），先跑 RED
- [ ] T2 `issue_create_contract.py`：重写 `platform_body`（HTML 机读注释 + 可见正文精简）
- [ ] T3 `issue_create_contract.py`：新增 `parse_machine_metadata`，收敛 `strip_repeated_header`
- [ ] T4 `platform-adapter.py::pull_raw_issue`：改用 `parse_machine_metadata`（新注释 + 旧 YAML 双格式）
- [ ] T5 `raw_reconciliation.py`：旧格式平台正文归一化，供对账比较
- [ ] T6 更新受影响既有测试（如 `test-raw-replica-body-cap.py`），跑 `test-issue-body-readability.py` 全绿
- [ ] T7 在 test-pre-merge 工位跑全量相关测试并回写 pre-tests 证据
