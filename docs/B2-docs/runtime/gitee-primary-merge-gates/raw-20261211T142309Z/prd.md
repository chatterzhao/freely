# PRD: 合并门禁平台角色中立化

- issue_id: I-20261211T142309Z-A
- milestone: M-20261211T142309Z-A

## Goal

gitee-primary / github-intake 配置下，pr-merge-guarded 与 raw closeout gate 不再把 github 当权威代码远端或唯一 PR 来源。

## 现状与根因

- `pr-merge-guarded` Local↔Remote sync 段 `git fetch github` + `refs/remotes/github/<branch>`，source 只推 gitee 时误判未推送代码。
- `raw_closeout_gate._open_pr_to_develop` 只跑 `gh pr list --base develop`，gitee open PR 不可见，造成关单死锁。
- `platform-roles.sh` 与 `platform-adapter.py:pr_open_check` 已提供平台中立能力，未被消费。

## 实现方案

1. sync 检查改用脚本已解析的 `_PM_PRIMARY_REMOTE`（`freely_platform_primary`），提示文案同步更新。
2. `_open_pr_to_develop` 委托新增 `_platform_pr_open`，调用 `platform-adapter.py:pr_open_check`；读失败仍判 None（debt），不伪造 absence。

## Dev-Loop Handoff

- RED：`test-gitee-primary-merge-gates.py` 三断言（sync 用 primary remote / closeout 用 pr_open_check / 行为断言 gitee open PR 可见）改前全失败。
- dev：两处改为平台中立调用；GREEN 三断言通过。
- 回归：test-closeout-deadlock.py 通过；test-develop-ff-before-merge.py 与 test-closeout-chain.py 的失败为 develop 既有陈旧测试，非本变更引入。
