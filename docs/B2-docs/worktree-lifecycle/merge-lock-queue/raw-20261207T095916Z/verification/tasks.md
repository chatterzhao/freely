# Tasks: I-20261207T095916Z-A 并发 merge 排队

- owner_issue: I-20261207T095916Z-A
- raw: raw-20261207T095916Z

## 任务分解

1. [T1] `pr-merge-guarded` `acquire_merge_lock` 活跃锁分支实现有界轮询
   - owner: I-20261207T095916Z-A
   - 变更: LIVE_LOCK 分支 sleep/waited/超时中止；`timeout<=0` 保持 fail-fast；`interval` 支持 `MERGE_LOCK_INTERVAL` env
   - 关联: AT-001, AT-002
2. [T2] 超时/忙碌提示增加 `--dry-run` 只读预判引导 + 声明拿锁后重验
   - owner: I-20261207T095916Z-A
   - 关联: AT-002
3. [T3] 新增契约测试 `docs/system/workspace/scripts/tests/test-pr-merge-lock-queue`
   - owner: I-20261207T095916Z-A
   - 覆盖 AT-001/AT-002/AT-003/AT-004
4. [T4] 将测试登记进 `bin/test-all` 的 CORE 与 CI_CORE
   - owner: I-20261207T095916Z-A
   - 关联: AT-004
5. [T5] 更新 usage/help 与命令文档中的并发语义说明
   - owner: I-20261207T095916Z-A
6. [T6] 更新 epics-map.svg（新增 story merge-lock-queue）+ milestones committed_issues
   - owner: I-20261207T095916Z-A
