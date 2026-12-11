# Tasks: scan remote claim doing guard
- issue_id: I-20261211T073212Z-A
- owner_issue: I-20261211T073212Z-A

## T-001 RED 测试
- 新建 docs/system/workspace/scripts/tests/test-scan-remote-claim-guard.py；三用例（函数映射/scan doing/--include-claimed）。
- 基线执行确认 RED。
## T-002 实现
- task-lifecycle-scan.py 新增 list_remote_claimed_keys + scan() 分支 + CLI flag。
## T-003 GREEN
- fix 与 test 工位跑测试全绿，写证据，更新 pre-tests。
## T-004 收口
- B1 终态 absorbed；IDN；PR/review/merge/wt-close。
