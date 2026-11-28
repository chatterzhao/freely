# PRD — I-20261128T125145Z-A

## 问题

判定类工位（把一批 raw 判为 dropped 并把证据文档交给 develop）在 `pr-create-guarded` Step 0b 被硬阻断：该步只接受 `phase_state=absorbed`。判定文档因此永远无法进入 develop，只能留在本地工位形成永久 debt；`governance-merge-gate` 里「dropped + 无代码文件可合并」的白名单实际不可达。

## 用户可见行为

| 场景 | 现状 | 目标 |
|------|------|------|
| dropped + 只改 `docs/B1-docs/` 等治理文档 | `pr-create-guarded` 退出，提示改 absorbed | 放行，打印 `phase_state=dropped (docs-only closeout) ✓` |
| dropped + 改了 `docs/system/workspace/scripts/` 等代码 | 退出（原因错：提示 absorbed） | 退出，原因准确：列出代码文件，说明 dropped 不得夹带代码 |
| absorbed | 放行 + replica 对账 | 不变 |
| proposed / 空 | 退出 | 不变 |

## 设计

新增纯函数模块 `docs/system/workspace/scripts/worktree/phase_gate.py`：

- `GOVERNANCE_DOC_PREFIXES`：与 `governance-merge-gate` 一致的治理文档白名单。
- `code_paths_among(paths)`：返回白名单之外的路径。
- `evaluate(phase, changed_paths)`：返回 `(allow: bool, message: str)`。
- CLI：`python3 phase_gate.py --project <root> --raw-key <key> --base <base>`，读取 `docs/B1-docs/<key>/issue.md` 的 `phase_state`，用 `git diff --name-only <base>...HEAD` 取变更集，退出码 0/1 表达放行/拒绝。

`pr-create-guarded` Step 0b 改为调用该模块（模块缺失时回退到原有内联判据，保持旧工位兼容）；`dropped` 放行时跳过 replica 对账（raw 已关闭，对账语义不适用）。

## 约束

- 不改变 `governance-merge-gate` 的任何行为；
- 白名单两处必须同源，单元测试锁死；
- `bin/` 不新增命令，避免 command_name_contract 与 projection 面变化。
