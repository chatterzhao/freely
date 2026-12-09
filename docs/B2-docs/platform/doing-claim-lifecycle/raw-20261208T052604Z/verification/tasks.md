# Tasks: I-20261208T052604Z-A wt-claim-decision 退出码契约补齐

- owner_issue: I-20261208T052604Z-A
- raw: raw-20261208T052604Z

## 任务分解

1. [T1] `platform-adapter.py` wt_claim_decision 三处补退出码（resume/acquired→0，degraded→1）
   - owner: I-20261208T052604Z-A
   - 关联: AT-001, AT-002, AT-003
2. [T2] 新增回归测试 `test-wt-claim-decision-exit-code.py`
   - owner: I-20261208T052604Z-A
3. [T3] 测试接入 `bin/test-all` CORE + CI_CORE
   - owner: I-20261208T052604Z-A
   - 关联: AC-5
4. [T4] 更新 milestones committed_issues 与 epics（复用 platform/doing-claim-lifecycle）
   - owner: I-20261208T052604Z-A