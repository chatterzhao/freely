# PRD: scan 过滤 prunable 幽灵工位

- issue_id: I-20261210T124316Z-A
- milestone: M-20261210T124316Z-A
- 来源：raw-20261210T124316Z（Gitee IL1Z0W / GitHub 对应镜像）

## Goal

让 `freely task-source-scan` 不再把 git 标记为 `prunable`（或目录已不存在）的工位注册当成有效工位列入 ready 待办；保持 scan 只读，不自动修改 git 注册。

## 现状与证据

- `task-lifecycle-scan.py:432 list_all_worktrees()` 解析 `git worktree list --porcelain` 时只识别 `worktree`/`branch`/`HEAD`，忽略 `prunable` 行。
- `task-lifecycle-scan.py:844` 把所有 worktree 按 raw key 索引进 `wt_by_raw`，随后 `all_keys.update()` 令幽灵 key 进入 ready。
- 本次项目迁移实操中，`git worktree list --porcelain` 曾有 6 个指向 `/workspace/freely-worktrees/...` 的 prunable 注册被列为收口待办；手动 `git worktree prune` 后消失。

## 实现方案

1. `list_all_worktrees()`：解析 porcelain 时按条目跟踪 `prunable` 标记；只在条目有效、未被标记且 `path.is_dir()` 时纳入返回。
2. `find_worktree()`：改为遍历 `list_all_worktrees()` 的结果，删除重复的 porcelain 解析逻辑，确保两处判定一致。
3. 新增测试：用临时 git 仓库制造真实 prunable 注册，验证过滤与有效工位不回归；真实项目上做一次含幽灵注册的 scan 端到端验证。

## 验收（Dev-Loop Handoff）

- AT-001：`list_all_worktrees()` 不返回 prunable / 目录缺失工位。
- AT-002：`find_worktree()` 不返回幽灵路径，且能找到有效工位。
- AT-003：真实项目含幽灵注册时 scan 的 ready 批次不含该 key；清理后正常。
- RED→GREEN 全绿，`check-cross-platform` 通过。

## 非目标

- 不自动执行 `git worktree prune`。
- 不改 scan 输出 schema / station 规则。
- 不改治理文档规则。
