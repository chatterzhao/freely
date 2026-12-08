# Implementation Decision Note — I-20261207T095916Z-A

- issue_id: I-20261207T095916Z-A

## Implementation Decision Note

- decision: 在 `acquire_merge_lock` 的 LIVE_LOCK 分支实现有界轮询排队（`MERGE_LOCK_INTERVAL`/`MERGE_LOCK_TIMEOUT`），超时打印明确中止并引导 `--dry-run` 只读预判；stale/orphan 清理与共享锁范围不变。
- why_this: 既有代码已声明 `MERGE_LOCK_TIMEOUT/waited/interval` 却从不使用（dead config），LIVE_LOCK 直接 fail-fast 与「waited」提示自相矛盾；多会话并发合并是真实工作流（本会话即遇到）。兑现配置意图可消除误导并免去人工重试，风险局限于活跃锁分支且超时有界。
- alternatives_considered: 方案 B——删除 dead config、维持 fail-fast 并把语义写进文档。否决理由：放弃排队体验，不改善并发，与「优秀 freely」方向相悖；且未利用已有配置。
- boundary_non_goals: 不改锁目录（继续 `--git-common-dir` 保护 develop）；不改 dry-run 只读语义、不以 dry-run 替代正式 merge；不引入 waiver/scope-skipping；不实现跨设备 doing 认领（属 raw-20261207T103836Z）。`timeout<=0` 退化为 fail-fast 以保持向后兼容。
- residual_risk: 单个 merge 最长等待 `MERGE_LOCK_TIMEOUT`（默认 300s）；测试在合成临时 git 仓库中验证排队/超时/dry-run，未在真实并发多会话端到端压测；正式合并的真实并发场景由 test-pre-merge 阶段补充验证。
