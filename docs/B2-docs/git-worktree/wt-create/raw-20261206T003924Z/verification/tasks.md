# Tasks — I-20261206T003924Z-A

1. [AT-001a/001b/001c] 编写 `docs/system/workspace/scripts/tests/test-wt-create-claim-exit.py`
   - 提取真实 `wt-create` 认领段
   - 桩 python3 模拟 rc=0/1/3
   - 断言提示块、恢复命令、退出码、是否继续
   - owner: I-20261206T003924Z-A
2. 登记 `bin/test-all`（CORE + CI_CORE）
   - owner: I-20261206T003924Z-A
3. 修复 `wt-create` 认领段 rc 捕获与提示文本
   - `_claim_rc=0`；`|| _claim_rc=$?`
   - rc=3 提示块补 `release-doing` / `wt-close` 与 self/other 说明
   - owner: I-20261206T003924Z-A
4. 文档同步 `docs/system/workspace/commands.md` wt-create 封装步骤
   - owner: I-20261206T003924Z-A
5. 回归验证：doing-claim 单测、wt-create 生命周期测试、guidance 测试
   - owner: I-20261206T003924Z-A
