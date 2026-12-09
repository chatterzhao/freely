# Implementation Decision Note — raw-20261205T094556Z

- issue_id: I-20261205T094556Z-A
- issue_path: docs/B2-docs/command-wrapper/install-command-parity/raw-20261205T094556Z/issues/I-20261205T094556Z-A.md

## Implementation Decision Note

- decision: 逐项删除缓存目录并让清理失败可见，用大环境变量回归钉住修复。
- why_this: 根因是 MSYS `-exec ... +` 在超大环境下无法批量 exec，且错误被 `|| true` 吞掉；逐项执行直接消除该限制，不放宽产物卫生断言。
- alternatives_considered: `find -print0 | while read` 改动面更大；Python 过滤改变工具职责；仅扩大环境限制属于掩盖问题。
- boundary_non_goals: 不改 allowlist/复制语义；不处理 deploy-skills 的 `xargs` 同族现象；不放宽卫生断言。
- residual_risk: 其他脚本仍可能使用批量 `-exec +` / `xargs`，在超大环境下静默失败；由各自 raw 跟踪。
