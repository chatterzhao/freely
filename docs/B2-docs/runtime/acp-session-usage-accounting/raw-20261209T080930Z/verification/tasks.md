# Tasks: I-20261209T080930Z-A

- [x] T1 新增 `docs/system/workspace/scripts/runtime/acp_usage.py`：USAGE_ALIASES（snake_case/OpenAI/camelCase）+ normalize_usage() + get_usage_int()（owner: I-20261209T080930Z-A）
- [x] T2 改造 `runtime/acp-bridge.py` `_track_context_ratio()`：经 normalize_usage 读 usage，camelCase 下仍写 bridge-context-ratio.txt
- [x] T3 改造 `runtime/run-acp-prompt.py` `send_prompt()`：经 normalize_usage 生成 [CACHE] 证据行
- [x] T4 单测 `docs/system/workspace/scripts/tests/test-acp-usage-field-names.py`（AT-001..AT-004，RED→GREEN）
- [x] T5 unit wrapper `docs/system/workspace/scripts/tests/unit/t-acp-usage-field-names-01.sh`（core-runtime gate）
- [x] T6 回归 `test-acp-session-routing.py all`（19 ok, 0 failed）
