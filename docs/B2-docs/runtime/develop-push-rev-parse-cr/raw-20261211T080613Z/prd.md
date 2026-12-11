# PRD: rev-parse 结果去 CR

## Goal
让前驱的平台漂移修复在本沙箱（rev-parse 带尾部 CR）真实生效。

## 方案
对 clean 态收敛块中所有 git rev-parse 输出做 `tr -d '
'` 清洗后再比较/推送。

## Dev-Loop Handoff
- 唯一改动面：cmd_develop_push clean 态收敛块。
- pre-tests 用 mock git 在 rev-parse stdout 追加 CR 做 RED/GREEN。
