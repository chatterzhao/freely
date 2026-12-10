# PRD — tool-registry-query --base-tool 补 Path + 拆失败归因

## Goal
消除 `--base-tool` 的 `NameError`，并把「registry 查询失败」与「slot 命名不合规」两类失败分开，不再把工具内部错误伪装成用户配置错误。

## 实现方案
1. `tool-registry-query.py`：补 `from pathlib import Path`；`--base-tool` 之外所有致命失败（registry 缺失、import 错误等）统一非零退出并在 stderr 打印明确诊断。
2. `_slot_base_tool`（runtime shell）：不再盲目 `2>/dev/null`；query 非零退出时向上返回显式失败状态。
3. `_validate_base_tool_from_slot`：新增「registry query failed」分支，与「Slot naming convention violation / Unsupported base_tool」分开。

## Dev-Loop Handoff
- owner: I-20261210T082759Z-A
- RED: 基线 `--base-tool` 抛 NameError、registry 缺失时误报 naming violation
- GREEN: 补 import 后合规 slot 解析成功；registry 缺失时报 query failed 而非 naming violation