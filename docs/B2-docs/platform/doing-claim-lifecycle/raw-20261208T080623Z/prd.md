# PRD: issue-sync 更新路径 preserve doing 标签

- issue_id: I-20261208T080623Z-A
- raw: raw-20261208T080623Z (GitHub #5018)
- epic/story: platform / doing-claim-lifecycle

## Goal

issue-sync 的 Gitee `update`/`batch` 整组替换标签时不再静默抹掉 `doing` 认领标签；`remove_label` 仍可显式摘除。

## 实现方案

1. `docs/system/workspace/scripts/runtime/gitee-issue.py`
   - 常量 `DOING_LABEL = "doing"`。
   - 纯函数 `preserve_doing(labels: str, current_names: list[str]) -> str`：把当前存在且非空、大小写无关匹配 `doing` 的标签并入 `labels`（若未含）。
   - `update` 子命令新增 `--preserve-doing`；`cmd_update` 在 labels 非空且 flag 置位时，先 `api_request GET` 读回 issue，再 `preserve_doing`。
2. `bin/issue-sync.d/lib-platform.sh:_gitee_update` 追加 `--preserve-doing`。
3. 新增回归测试 `tests/test-gitee-update-preserve-doing.py`，接入 `bin/test-all`。

## Dev-Loop Handoff

- 文件：`docs/system/workspace/scripts/runtime/gitee-issue.py`、`bin/issue-sync.d/lib-platform.sh`、`docs/system/workspace/scripts/tests/test-gitee-update-preserve-doing.py`、`bin/test-all`。
- RED：先写测试，当前 `preserve_doing` 不存在 / `_gitee_update` 不传 flag → 断言失败。
- GREEN：实现后全绿；`bin/test-all` 相关子集回归。

## 跨平台说明

改动为纯 Python 字符串集合并 + bash 追加一个 flag，无 OS/路径/编码/锁/临时文件反模式——符合 `docs/CROSS_PLATFORM_CONTRACT.md`，无新增跨平台风险。