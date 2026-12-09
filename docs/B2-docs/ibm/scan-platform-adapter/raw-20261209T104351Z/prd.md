# PRD: scan 平台 issue 只按标题区分 [RAW-*]/[I-*]

## Goal
平台 issue 关联到 raw 时只按标题前缀判定身份，不再扫 body，避免 `[I-*]`（正文含 `promoted_from: raw-...`）被误绑为 raw 副本。

## 实现方案
1. `task-lifecycle-scan.py` 新增纯函数 `platform_issue_raw_key(title)`：
   - `^\s*\[RAW-<key>\]` → 返回 key；
   - `^\s*\[?I-` → None（linked，不归 raw）；
   - 否则 title-only `extract_raw_key(title)` 回退（旧标题兼容）。
2. 4 处调用统一：`_build_raw_key_index`、L810/L828（all_keys/platform_open）、L1072（1c platform-only）。均不再拼 body。
3. `extract_raw_key` docstring 从「title + body」修正为「arbitrary text」。

## Dev-Loop Handoff
- 实现：`docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`。
- 测试：`docs/system/workspace/scripts/tests/test-scan-title-only-raw-key.py`。
- RED：`platform_issue_raw_key` 不存在 → AttributeError。
- GREEN：7 断言全 PASS。
