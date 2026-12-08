---
issue_id: I-20261204T115207Z-A
issue_path: docs/B2-docs/gate/promote-finalize-utf8/raw-20261204T115207Z/issues/I-20261204T115207Z-A.md
phase_state: completed
---

- issue_id: I-20261204T115207Z-A
- issue_path: docs/B2-docs/gate/promote-finalize-utf8/raw-20261204T115207Z/issues/I-20261204T115207Z-A.md

# Implementation Decision Note

- decision: 在 `cmd-promote-finalize.sh` 生成收口评论的 `python3 -c` 前加 `PYTHONIOENCODING=utf-8`。
- why_this: raw issue.md 是 strict UTF-8 契约；GBK 控制台下 Python 子进程按默认编码输出中文字节会污染文档，且后续 `_fm_get` 静默吞掉 UnicodeDecodeError，导致关闭逻辑误判。
- alternatives_considered: 把中文改成 ASCII（损失可读性）；全局设 PYTHONIOENCODING（影响面过大）；用 printf 拼字符串（失去 JSON 解析能力）。均不采用。
- boundary_non_goals: 不改文档契约、不改平台写路径、不改其它命令。
- residual_risk: 其它脚本若也用 python3 -c 输出中文到 strict UTF-8 文件，需按同样模式单独修复。
