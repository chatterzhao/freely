---
schema_version: '1'
local_id: raw-20261209T080930Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T080930Z-A
platform_ids:
  gitee:
    issue_id: IL1N4M
    url: https://gitee.com/zhaoquan/freely/issues/IL1N4M
    synced_at: ''
  github:
    issue_id: '5195'
    url: https://github.com/chatterzhao/freely/issues/5195
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/issues/I-20261209T080930Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T08:09:31Z'
updated_at: '2026-12-09T11:01:26Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T080930Z-A
source_candidate: ''
completed_at: '2026-12-09T10:28:04Z'
closeout_note: ''
severity: P1
---

# fix: usage 字段名硬编码 snake_case，camelCase 的 ACP 工具上下文追踪失效

<!-- workflow_kind: fix -->

## 背景 / 问题

ACP `session/prompt` 结果里的 `usage` 字段名被硬编码为 snake_case 读取。返回 camelCase 的 ACP 实现会让上下文用量统计静默归零，进而让基于上下文水位的会话轮转失效。

## 证据

`docs/system/workspace/scripts/runtime/acp-bridge.py:445-447`（`_track_context_ratio`）：

```python
usage = result.get("usage") or {}
total_tokens = usage.get("total_tokens") or 0
...
context_window = usage.get("model_context_window") or 0
```

`docs/system/workspace/scripts/runtime/run-acp-prompt.py:615-619`：

```python
cache_hit  = usage.get("cache_read_input_tokens") or usage.get("prompt_cache_hit_tokens") or 0
cache_miss = usage.get("cache_creation_input_tokens") or usage.get("prompt_cache_miss_tokens") or 0
input_tokens  = usage.get("input_tokens") or usage.get("prompt_tokens") or 0
output_tokens = usage.get("output_tokens") or usage.get("completion_tokens") or 0
total_tokens  = usage.get("total_tokens", 0)
```

实测 qoder `session/prompt` 返回：

```json
"usage": {"inputTokens": 0, "outputTokens": 0, "totalTokens": 0,
          "cachedReadTokens": 0, "cachedWriteTokens": 0}
```

全部 camelCase，与上述任一 snake_case key 都不匹配。

## 影响

- `_track_context_ratio` 中 `total_tokens` 取到 0 → 直接 `return`，`context_ratio` 标记文件永不写入
- `run-acp-prompt.py` 走到 `total_tokens == 0 and input_tokens == 0` 的兜底分支，用 `prompt_bytes // 4` 估算，cache 统计恒为 0
- `.freely/config.toml` 的 `CONTEXT_WARN_RATIO` / `CONTEXT_ROTATE_RATIO` / `ROTATE_ON_CONTEXT_COMPACTED` 对这类工具不生效 —— 会话不会按上下文水位轮转，可能撞上下文上限
- `[CACHE]` 证据行里的 cache_hit / cache_miss 恒为 0，掩盖真实缓存行为

## 期望

usage 字段名解析改为可配置/多命名风格兼容：
- 优先方案：在 registry 增加 `usage.field_map`（或等价字段），由工具声明自己的 usage key；运行时按声明读取，未声明时回退到现有 snake_case + OpenAI 风格兼容列表
- 最低方案：在现有读取处补 camelCase 候选（`inputTokens` / `outputTokens` / `totalTokens` / `cachedReadTokens` / `cachedWriteTokens` / `modelContextWindow`）

## 验收

- 返回 camelCase usage 的 ACP 工具，`context_ratio` 标记文件被正确写入
- `[CACHE]` 行的 input / output / cache_hit / cache_miss 反映真实值而非 0
- 现有 snake_case 工具（claude / codex / opencode / cline）统计结果不变
- 未提供 usage 的工具仍走估算兜底，不崩

> **Freely 治理**：这是 raw issue `raw-20261209T080930Z`。实现前请用 `wt-create --raw-key 20261209T080930Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
