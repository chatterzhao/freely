---
issue_id: I-20261201T061214Z-A
issue_path: docs/B2-docs/platform/issue-sync-modules/raw-20261201T061214Z/issues/I-20261201T061214Z-A.md
phase_state: completed
---

- issue_id: I-20261201T061214Z-A
- issue_path: docs/B2-docs/platform/issue-sync-modules/raw-20261201T061214Z/issues/I-20261201T061214Z-A.md

# Implementation Decision Note

- decision: `_fm_get`/`_fm_has_key` 改为 stdin 读字节 + UTF-8 解码（复用 wt-close 已验证做法）；`_fm_set` 用 `_py_path` 规范化路径；移除 `2>/dev/null || true` 静默吞错。
- why_this: 原生 Windows python 无法打开 MSYS `/d/...` 路径，原实现把读取失败当"没有值"，导致 platform_ids 读空、平台写降级/漏平台。
- alternatives_considered: 全局设 PYTHONUTF8（不解决路径）；改 CLI 支持 stdin（影响面大）；保留静默吞错（根因未修）。均不采用。
- boundary_non_goals: 不改 frontmatter CLI 契约；不改平台适配器；不改其它 issue-sync 模块。
- residual_risk: `_fm_set` 仍依赖 `_py_path`（cygpath）可用；POSIX 下为 no-op，行为不变。
