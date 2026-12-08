# PRD: 平台能力角色与主仓权威

## Goal
把「平台集合无角色」改造为 opt-in 的能力角色模型，使 GitHub 抖动不再拦停 Freely 生命周期，同时不降低 fail-closed 强度。

## 实现方案
见 `issues/I-20261207T072749Z-A.md` 的方案节。核心是新增 `platform_roles.py` 单一真源，并在 reconcile / claim / PR aggregation / gate 四处消费；未配置角色时保持 legacy 语义。

## Dev-Loop Handoff
- 测试：`docs/system/workspace/scripts/tests/test-platform-capability-roles.py`（AT-001..009）
- 改动文件：`sync/platform_roles.py`（新）、`lifecycle/raw_reconciliation.py`、`sync/platform-adapter.py`、`sync/pr_lifecycle.py`、`lifecycle/raw-reconciliation-gate.py`
- 未覆盖的 shell 侧改动见 tasks.md 的 pending 项；不得在 PR 中静默宣称已完成。
