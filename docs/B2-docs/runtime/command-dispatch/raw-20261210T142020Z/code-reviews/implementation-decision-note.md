# Implementation Decision Note — I-20261210T142020Z-A

## Implementation Decision Note

- issue_id: I-20261210T142020Z-A
- issue_path: docs/B2-docs/runtime/command-dispatch/raw-20261210T142020Z/issues/I-20261210T142020Z-A.md
- decision: 将 bin/milestone-close 索引模式改为 100755，并把 bin/freely 的分发改为 exec bash 调用。
- why_this: core.fileMode=false 使工作树 chmod 不入索引；仅有模式位修复在异常环境仍可能失效，bash 调用是双保险。
- alternatives_considered: (1) 仅工作树 chmod —— fileMode=false 无效，否决；(2) 批量修所有 bin 脚本 —— 超 scope，另立 issue，否决。
- boundary_non_goals: 不改 milestone-close 实现；不改其他 bin 脚本；不处理同类脚本模式。
- residual_risk: 无；bash 调用与执行位修复互不冲突。
- verdict: pass
