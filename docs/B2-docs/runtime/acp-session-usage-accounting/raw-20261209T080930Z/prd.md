# PRD: ACP usage 字段命名兼容（共享规范化器）

## Goal
让 Freely 的 ACP 上下文用量统计对所有 usage 命名风格（snake_case / OpenAI / camelCase）都正确工作，恢复基于上下文水位的会话轮转（`CONTEXT_WARN_RATIO` / `CONTEXT_ROTATE_RATIO` / `ROTATE_ON_CONTEXT_COMPACTED`）。

## 现状与缺口
- `acp-bridge.py::_track_context_ratio`：`usage.get("total_tokens")` / `usage.get("model_context_window")`，camelCase 下取 0 → 提前 return，ratio 标记文件永不写入。
- `run-acp-prompt.py::send_prompt`：`cache_read_input_tokens` / `prompt_cache_hit_tokens` 等 snake_case 别名，camelCase 下全 0 → `[CACHE]` 走 `prompt_bytes // 4` 估算。
- 同文件已有反证：`acp-bridge.py` 读 models 时已双读 `contextWindow` / `model_context_window`，说明多风格兼容是既有约定。

## 实现方案
1. **`runtime/acp_usage.py`（新增，单一真源）**
   - `USAGE_ALIASES`：canonical → 别名元组，优先级 = Anthropic(snake) → camelCase → OpenAI。
   - `normalize_usage(usage)`：返回 `{input_tokens, output_tokens, total_tokens, cache_read_input_tokens, cache_creation_input_tokens, model_context_window}`，全部 int；`total_tokens` 为 0 时用 input+output 推导。
   - `get_usage_int(usage, field)`：按别名序取首个非零值。
2. **`acp-bridge.py`**：`_track_context_ratio` 用 `normalize_usage`；context window 仍保留 `models.availableModels[].contextWindow` 兜底。
3. **`run-acp-prompt.py`**：`send_prompt` 的 usage 读取用 `normalize_usage`；保留 `total_tokens==0 and input_tokens==0` 时字节估算兜底。

## Dev-Loop Handoff
- 新增测试：`docs/system/workspace/scripts/tests/test-acp-usage-field-names.py`（AT-001..AT-004）。
- unit wrapper：`docs/system/workspace/scripts/tests/unit/t-acp-usage-field-names-01.sh`。
- RED：`acp_usage.py` 不存在 → FileNotFoundError + 8 条静态断言失败（见 red.log）。GREEN：29 断言全绿（见 green.log）。
- 不改 `run-acp-prompt.py` 的 CLI 契约与传输层。
