# PRD: wt-create 认领前先校验 develop 干净

- issue_id: I-20261210T130754Z-A
- milestone: M-20261210T130754Z-A

## Goal

消除「wt-create 先写 doing 认领、后因 develop dirty 失败退出」导致的悬挂认领：在认领发生前用只读检查拦截 dirty develop，使失败路径零副作用。

## 现状与根因

- `docs/system/workspace/scripts/worktree/wt-create:414-473` 完成 doing 认领（双平台标签 + 本地归属）。
- `docs/system/workspace/scripts/worktree/wt-create:1051-1079` 才做 develop 同步与 dirty 检查，dirty 时 `exit 1`。
- 两者之间没有回滚，导致 raw issue 被标记为其他会话占用。

## 实现方案

在认领块前插入只读预检（option A）：

1. 仅当主工位 `HEAD` 为 `develop` 时检查；
2. `git diff --quiet HEAD --` 与 `git diff --cached --quiet` 任一失败 → 输出既有错误文案并 `exit 1`；
3. 不 fetch、不 update-ref、不调用平台适配器；
4. 保留原 1073 行检查作为兜底。

## Dev-Loop Handoff

- 先写 `docs/system/workspace/scripts/tests/test-wt-create-dirty-precheck.py` 并确认 RED（pre-check 标记不存在）。
- 再在 wt-create 中加入带固定标记的预检块，使测试 GREEN。
- 跑既有认领测试与 `freely check-cross-platform`。
- 证据写入 `verification/test-evidence/`；pre-tests.md 中四个 AT 全部 green/pass。
