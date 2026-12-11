# PRD — I-20261210T050149Z-A

- issue_id: I-20261210T050149Z-A

## Goal
关闭任何 issue 后，双平台不残留 doing 标签；无本地 claim、重复释放、Gitee 404 均能正确收束。

## Dev-Loop Handoff
- 按 pre-tests.md AT-001/AT-002/AT-003 RED→GREEN。
- 只改 `platform-adapter.py` 与 `raw_lifecycle_effects.py` 的关闭/释放路径；不改 usage/文档。
- 每个 AT 用 unit wrapper 在 test-pre-merge 跑全绿后提 PR。
