# Implementation Decision Note — I-20261211T073212Z-A

## Implementation Decision Note

- issue_id: I-20261211T073212Z-A
- issue_path: docs/B2-docs/runtime/scan/raw-20261211T073212Z/issues/I-20261211T073212Z-A.md
- decision: scan 新增 list_remote_claimed_keys(project) 读取 git ls-remote --heads，按 raw key 匹配远端 fix/feature 分支；命中则 emitting doing item（ready=false），并加 --include-claimed 逃生口。
- why_this: 平台 doing label 不是唯一 claim 信号；真实事故 raw-20261210T111642Z 因缺远端分支检查被重复开工并分叉。只读单文件改动即可阻断主路径。
- alternatives_considered: (1) wt-create 查 PR API ownership —— 跨模块且平台不可读时 fail-closed 阻断所有 wt-create，否决；(2) 要求人工打 doing label —— 不可强制，否决。
- boundary_non_goals: 不写平台 label；不调用 PR API（PR ownership 判定留 follow-up）；不改平台 doing label 过滤；不改有本地 worktree 的 key 决策；不自动过期 stale 远端分支。
- residual_risk: 远端读取超时时 fail-open，可能漏排除；平台 label 仍生效，且 --include-claimed 可人工对账。
- verdict: pass
