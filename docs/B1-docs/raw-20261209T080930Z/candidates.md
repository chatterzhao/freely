---
candidate_id: C-20261209T080930Z-A
status: promoted
source_raw: raw-20261209T080930Z
created_at: 2026-12-09
milestone: M-20261209T080930Z-A
---

## C-20261209T080930Z-A: ACP usage 字段命名兼容（共享规范化器）

- candidate_format_version: v2
- title: ACP usage 字段命名兼容（camelCase/snake_case/OpenAI 共享规范化器）
- status: promoted
- design_verdict: 实现不完整
- anchor_refs: docs/system/workspace/tools.md（context-window usage 是轮转触发）；runtime/run-acp-prompt.py:614（Supports both Anthropic and DeepSeek cache field names）；runtime/acp-bridge.py:455-456（已双读 contextWindow/model_context_window）；tests/test-freely-session-rotation:657（previous_context_ratio 断言）
- decision_reason: 多来源兼容意图已存在但只覆盖 snake_case/OpenAI 两族；camelCase 族无读取路径，导致 ratio 永不落盘、[CACHE] 恒 0。用共享规范化器补齐解析面，避免两处别名表漂移，也不引入新的 registry 配置面（IL1N3V 已暴露死配置风险）。
- next_action: B2 物化 I-20261209T080930Z-A（prd/pre-tests/tasks/IDN）→ RED 测试 → dev 实现 acp_usage.py + 两处调用点改造 + unit wrapper
- revisit_trigger: 出现第四种命名风格且别名表无法覆盖时，再评估 registry usage.field_map 声明式扩展
- acceptance_criteria:
  - camelCase usage（inputTokens/outputTokens/totalTokens/cachedReadTokens/cachedWriteTokens/modelContextWindow）被正确解析，`_track_context_ratio` 写出非空 ratio 标记文件
  - `[CACHE]` 行 input/output/cache_hit/cache_miss 反映真实值而非 0
  - 现有 snake_case/OpenAI 风格工具（claude/codex/opencode/cline）统计结果不变
  - 未提供 usage 的工具仍走估算兜底，不崩；total 缺失时用 input+output 推导
- promotion_gate: 上述四条验收在 pre-tests 中逐条可执行，且 acp_usage 纯函数单测 + unit wrapper 可在 core-runtime 门禁下运行
- open_questions: []
- acceptance_reviews:
  - reviewer: self-b1
  - mode: plan-subagent
  - summary: 根因（usage 键名硬编码）与既有兼容意图已确认；方案 A 以单一规范化器覆盖三族命名，保留 snake_case 行为并避免配置面死配置风险
  - verdict: pass
- promoted_issue_id: I-20261209T080930Z-A
- promoted_issue_path: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/issues/I-20261209T080930Z-A.md
- milestone: M-20261209T080930Z-A
- session_refs: []
