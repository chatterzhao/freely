# Freely 首跳入口（L0）

只回答四件事；细节去下面链接查。

## 1. 现在在哪

- 主仓 `develop` 是受保护主管工位：禁止直接写入、提交。
- 实际开发必须在 `fix/*` 或 `feature/*` 工位进行：`freely wt-create --raw-key <key> --source platform --kind fix|feature --slug <slug>` 后 `cd` 到工位。
- 测试工位是 `test-pre-merge-*`：只验证，不产生原创提交。

## 2. 下一步做什么

1. 平台找 issue：`freely task-source-scan --project <root>` 或看 Gitee/GitHub open issues。
2. 有问题先 `freely feedback --title "<fix|feat|docs: ...>" --kind fix|feature --body "..."`。
3. 建工位 → B1 预研 → B2 设计 → RED → dev → GREEN → PR → merge → 收口。
4. 查状态：`freely live-status --project <root>` / `freely fleet-status --project <root>`。

## 3. 三条硬约束

1. 禁止绕过门禁：`--no-verify`、`--force`、`--admin`、裸 `git push`/`gh pr create` 全部禁止。
2. 先治理后代码：B1 → B2 → pre-tests → RED → 实现 → GREEN，顺序不可变。
3. develop 只接受受控合并：唯一入口 `freely pr-merge-guarded develop <branch>`。

## 4. 去哪查细节

- L0 治理：[CONSTITUTION](CONSTITUTION.md)、[LAWS](LAWS.md)、[PROJECT_INTENT](PROJECT_INTENT.md)、[AGENTS](../AGENTS.md)
- L1 能力：[skills](system/workspace/skills/)、[commands.md](system/workspace/commands.md)
- L2 执行：[scripts](system/workspace/scripts/)、[bin](../bin/)

## 常见任务（复制即可）

修 bug：

```
freely feedback --title "fix: ..." --kind fix --body "..."
freely wt-create --raw-key <key> --source platform --kind fix --slug <slug>
cd <worktree>; B1→B2→RED→dev→GREEN
freely pr-create-guarded; freely pr-review-guarded <branch>
freely pr-merge-guarded develop <branch>; freely wt-close --raw-key <key>
```

做 feature：同上，`--kind feature`，分支前缀 `feature/`。
发版/同步 develop：`freely develop-push attempt`。
