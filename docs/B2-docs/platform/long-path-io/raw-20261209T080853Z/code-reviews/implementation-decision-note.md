# Implementation Decision Note — I-20261209T080853Z-A

- issue_id: I-20261209T080853Z-A
- issue_path: docs/B2-docs/platform/long-path-io/raw-20261209T080853Z/issues/I-20261209T080853Z-A.md

## Implementation Decision Note

- decision: 契约补 CP-008；新增共享 longpath_io（Windows `\?\` 前缀，POSIX 透传）；CP-008 enforced-set rollout；docs-migrate 改用 helper 并把单文件 I/O 错误记为 io_error。
- why_this: raw 实测扩展长度前缀是唯一可行方案；共享封装避免 20+ 脚本重复；enforced-set 避免全仓一次性改造阻断所有 PR。
- alternatives_considered: chdir/相对路径（实测无效）；8.3 短名（实测禁用）；全仓一次性改造（范围失控）；utf8-env.sh（只设编码）。
- boundary_non_goals: 不改 migrate/scan 语义；不降 UTF-8；不引 locale；不复制契约规则正文。
- residual_risk: CP-008 当前只在 enforced-set 文件生效，其它脚本仍需后续 rollout；已在契约与 gate 注释中记录。
