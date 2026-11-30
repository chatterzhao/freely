---
issue_id: I-20261130T095609Z-A
issue_path: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/issues/I-20261130T095609Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261130T095609Z-A
- issue_path: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/issues/I-20261130T095609Z-A.md

## Implementation Decision Note

- decision: 新增单一 UTF-8 helper 与入口环境片段；机器数据 strict、终端展示 replace；P0/P1 文本边界显式 UTF-8。
- why_this: 失败来自 locale 依赖分散在 stdio、subprocess、文件与入口；逐处特判会继续漂移，单一契约可测试。
- alternatives_considered: 仅逐文件加 encoding（否决，入口与 stdio 仍漂移）；等 Python 3.15（否决，当前已失败）；在展示层 replace 解决假失败（否决，会污染机器数据）。
- boundary_non_goals: 不修改路径/config/seed 语义/package containment（073134Z）；不改 git 引用或 git config。
- residual_risk: POSIX `LC_ALL=C` 只能由 macOS/CI 真机执行；本机只能验证 Windows GBK 场景。
