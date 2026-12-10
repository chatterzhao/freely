# Tasks — I-20261210T112350Z-A

Owner issue: `I-20261210T112350Z-A`

- [x] T-001 (B1/B2): 根因分析、候选、milestone、pre-tests 设计
- [x] T-002 (RED→dev): 新增 `test-raw-issue-pull-help-parity.py`，基线确认 RED（6 ok / 4 failed）；修改 `runtime/freely:1106` usage 行移除 `--project`、补 `--platform`
- [x] T-003 (test): 在 test-pre-merge 工位同步 dev 提交，执行 pre-tests 全部 GREEN（10 ok / 0 failed），确认 `--project` 仍按设计被拒绝
- [x] T-004 (close): pr-create → pr-review → pr-merge → wt-close
