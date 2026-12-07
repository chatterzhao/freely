# PRD — I-20261201T092635Z-A

## Goal

让 bin/test-all 逐用例记录耗时并可发现/对比慢用例，不改 SUMMARY 契约。

## 实现方案

1. bin/test-all 增 `--timings-report` 参数。
2. 每个用例结束 `printf '%s\t%s\t%s\t%s\t%s\n' "$name" "$rc" "$elapsed" "$MODE" "$head" >> "$TSV"`。
3. 循环后 python3 汇总 TSV → `.freely/run/test-all-timings.json`（tests 数组 + mode/head/generated_at）。
4. SUMMARY 附近按 elapsed 降序打印 `[test-all] slow tests`（>=10s 或 top 5）。
5. `--timings-report` 时用上一份 JSON（.prev）对比，标显著变慢（new > prev*1.5 且差 >=5s）。

## Dev-Loop Handoff

- 改动：bin/test-all、新增 test-test-all-timings.py。
- RED：无 timings 文件、无 slow tests 段。
- GREEN：AT-001/AT-002 通过；SUMMARY/verified subset 不变。
- 验收见 `verification/pre-tests.md`。