# PRD — governance-check 加 rg 缺失兜底

## Goal

让 governance-check 在 rg 不可用时仍能正确执行字段存在性检查，消除 6884 条误报；有 rg 时行为不变。

## 实现方案

1. 在 `docs/system/workspace/scripts/quality/governance-check` 顶部（`set -euo pipefail` 之后）加入：

```bash
# BEGIN rg compat shim
if ! command -v rg >/dev/null 2>&1; then
  rg() {
    local -a _opts=()
    while [[ $# -gt 0 ]]; do
      case "$1" in
        -n) _opts+=(-n); shift ;;
        --fixed-strings|-F) _opts+=(-F); shift ;;
        -q|--quiet) _opts+=(-q); shift ;;
        -i) _opts+=(-i); shift ;;
        --) shift; break ;;
        -*) _opts+=("$1"); shift ;;
        *) break ;;
      esac
    done
    grep -E "${_opts[@]}" "$@"
  }
fi
# END rg compat shim
```

2. 新增测试 `docs/system/workspace/scripts/tests/test-governance-check-rg-fallback.py`：
   - 静态断言标记块与 `command -v rg` 存在；
   - 提取真实块 → bash 在无 rg PATH 下 source → 对 fixture 执行 `rg -n --fixed-strings`，断言有/无字段的结果正确；
   - 断言有 rg 时不覆盖（通过检查 shim 的 `if ! command -v rg` 守卫）。

## Dev-Loop Handoff

严格 TDD：先跑测试确认 RED（无标记块），再加 shim，再跑 GREEN。不改检查字段/门槛语义。完成后 test-pre-merge 验证 → pr-create → pr-review → pr-merge → wt-close。
