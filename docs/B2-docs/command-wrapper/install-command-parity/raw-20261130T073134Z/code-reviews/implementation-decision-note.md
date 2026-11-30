---
issue_id: I-20261130T073134Z-A
issue_path: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/issues/I-20261130T073134Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261130T073134Z-A
- issue_path: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/issues/I-20261130T073134Z-A.md

## Implementation Decision Note

- decision: 在 Bash/Python 边界统一接受 POSIX 与 drive-letter 绝对路径；init 先物化目录/配置；seed 无 symlink 权限时 fail-fast；package 用 canonical containment 并生成双 launcher。
- why_this: Windows fresh clone 的阻断来自跨脚本表示不一致，局部特判会持续复发；统一契约可测试且保留现有安全门禁。
- alternatives_considered: 局部 D:/ 特判（否决，重复真相）；只支持 WSL（否决，不解决当前用户）；symlink 失败复制 agent-table（否决，破坏单一真相）。
- boundary_non_goals: 不实现编码 helper（raw-20261130T095609Z）；不关闭 hook；不放宽 package containment；不修改分支模型。
- residual_risk: Windows Developer Mode/终端差异仍需真机矩阵；UTF-8 raw 合并后必须 restack 复测。
