# PRD: feedback edit 平台发现独立模块

- issue_id: I-20261206T081327Z-A
- milestone: M-20261206T081327Z-A

## Goal

让 `freely feedback edit` 在没有本地 raw 文档时可靠更新双平台标题/正文，且不要求 wt-create。

## 用户可见行为

1. `feedback create` 后立即 `feedback edit --raw-key <key> --title ... --body ...` 成功，双平台标题/正文更新。
2. 某平台无法发现 issue_id 时，命令非零退出并逐平台打印可操作错误，不误报成功。
3. 本地 issue.md 存在时行为不变。
4. `comment` 语义不变。

## 实现方案

1. 新增 `docs/system/workspace/scripts/sync/feedback_edit_discovery.py`（stdlib only）。
2. `cmd_feedback` edit 分支的无本地文档路径改为 `printf '%s' | python3 module`，删除内联 `python3 -c` 字符串。
3. 新增单测 `test-feedback-edit-platform-discovery.py`：模块合法/部分失败/畸形输入 + 静态断言 edit 分支无内联 python 调用。
4. dogfood E2E：创建临时 raw → edit → 校验 → 用 issue-sync close 关闭，证据落 verification/test-evidence/。

## Dev-Loop Handoff

- RED：模块与静态断言在现有实现上失败；dogfood edit 复现失败。
- dev：实现模块与 bash 调用替换。
- GREEN：单测、静态断言、全量 CI、dogfood edit 全绿。

## 非目标

- 不要求 wt-create、不写本地 issue.md。
- 不改 platform-adapter 契约与 comment 语义。
