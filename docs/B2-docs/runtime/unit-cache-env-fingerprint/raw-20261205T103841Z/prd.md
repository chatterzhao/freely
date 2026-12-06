# PRD — I-20261205T103841Z-A

## Goal

让 unit 缓存指纹反映 python3 解释器与 PATH，坏环境失败不再被重放到正确环境。

## 实现方案

1. `run_cached.sh` `_fingerprint` 增：`command -v python3`/`sys.executable`、`PATH` sha256、`env | wc -c` 摘要；`CACHE_VERSION="v2"`。
2. 新增 `tests/test-unit-cache-env-fingerprint.py`（AT-001 静态、AT-002 双解释器 miss）。

## Dev-Loop Handoff

- 改动：run_cached.sh、新增测试脚本。
- RED：AT-001 无解释器/PATH；AT-002 同 KEY 单缓存。
- GREEN：两者通过；稳定环境仍命中；NO_CACHE 保留。
- 验收见 `verification/pre-tests.md`。
