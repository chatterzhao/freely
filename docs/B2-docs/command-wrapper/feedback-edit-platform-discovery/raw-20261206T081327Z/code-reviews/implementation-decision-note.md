---
issue_id: I-20261206T081327Z-A
issue_path: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/issues/I-20261206T081327Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261206T081327Z-A
- issue_path: docs/B2-docs/command-wrapper/feedback-edit-platform-discovery/raw-20261206T081327Z/issues/I-20261206T081327Z-A.md

## Implementation Decision Note

- decision: 把平台发现 ID 提取移到独立 Python 模块，bash 只传 JSON；edit 分支不再内联含花括号的 Python。
- why_this: 真实 bash -x 证明内联字符串被花括号展开与逗号分词破坏；模块边界让该逻辑可单测且消除 shell 解析差异。
- alternatives_considered: 增加转义（脆弱、仍不可单测）；要求 wt-create（违反 raw 验收 4）。
- boundary_non_goals: 不改 platform-adapter 契约、不要求 wt-create、不写本地 issue.md、不改 comment 语义。
- residual_risk: dogfood 用例会创建临时平台 issue；脚本必须显式关闭并在失败路径也执行清理。
