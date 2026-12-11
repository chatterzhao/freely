# PRD — --json 模式抑制 dev banner

## Goal
`--json` 模式下 `freely` 的所有输出（含被 harness 合并的 stderr）只含 JSON；非 `--json` 命令保留人类 dev 提示。

## 实现方案
1. `bin/freely` 的 `_is_dev` 分支：遍历 `"$@"`，若含精确 `--json` 则不打印 banner。
2. 新增 `docs/system/workspace/scripts/tests/unit/test-freely-json-banner-01.py`：以真实子进程运行 `bin/freely harness-status --project <root> --json`，断言 stdout 可 `json.loads`、stderr 无 banner；再运行非 json 命令断言 banner 仍在。
3. RED→GREEN：基线时 stderr 含 banner（测试失败），修复后全绿。

## Dev-Loop Handoff
- owner: I-20261210T135832Z-A
- RED: `test-freely-json-banner-01.py` 中「stderr 无 banner」断言失败
- GREEN: 三条断言全通过，非 json 回归保留
