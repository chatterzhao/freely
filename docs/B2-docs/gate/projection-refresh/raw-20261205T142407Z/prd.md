# PRD — raw-20261205T142407Z

- issue_id: I-20261205T142407Z-A

## 背景

084654Z 合并后，develop 1e1510960 的 `freely projections verify` 失败两处（`bin/wt-create`、`bin/wt-close`），全量 CI 中 `test-bin-projection.py` 3 failed。已有 verifier 能发现问题，但 guarded merge 没有在最终树上消费它。

## 目标

1. 刷新当前 develop 的 `projection.lock`，恢复 `freely projections verify` rc=0。
2. 让 `--dry-run` 与正式 merge 的 staged tree 都执行投影一致性校验，漂移即阻断。
3. 用回归测试钉住两条调用点，避免未来合并把检查删掉。

## 模块

| 模块 | 文件 | 变更 |
|---|---|---|
| 门禁 | `docs/system/workspace/scripts/worktree/pr-merge-guarded` | 新增 helper；dry-run 与 staged tree 调用 |
| 生成器 | `freely projections record` | 刷新 `projection.lock`（67 entries） |
| 回归 | `docs/system/workspace/scripts/tests/test-merge-gate-projections.py` | RED/GREEN 钉住 gate 契约 |
| 注册 | `bin/test-all` | CORE/CI_CORE 纳入新回归 |

## 验收

见 `verification/pre-tests.md`。

## 非目标

- 不改 `projection_verify.py` 的 hash/verify 算法。
- 不直接修改 `bin/wt-*` 投影 shim。
- 不处理其他平台的投影目录漂移。
