# Tasks — I-20261210T122017Z-A

Owner issue: `I-20261210T122017Z-A`

- [x] T-001 (B1/B2): 根因分析、候选、milestone、pre-tests 设计
- [x] T-002 (RED→dev): 新增 `test-issue-index-dispatch.py`，对未修 develop 基线确认 RED（0 ok / 4 failed）；在 `bin/freely` 补 `issue-index` thin 分发、`bin/issue-index` 补 `--project "$ROOT_DIR"`；对修复工位确认 GREEN（4 ok / 0 failed）
- [x] T-003 (test): 在 test-pre-merge 工位同步 dev 提交，重跑 dispatch 测试（4 ok/0 failed）与 check-bin-projection（ok）全绿
- [ ] T-004 (close): pr-create → pr-review → pr-merge → wt-close
