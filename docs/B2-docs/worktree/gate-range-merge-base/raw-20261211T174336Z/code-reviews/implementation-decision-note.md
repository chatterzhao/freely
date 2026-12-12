# Implementation Decision Note — I-20261211T174336Z-A
- issue_id: I-20261211T174336Z-A
- issue_path: docs/B2-docs/worktree/gate-range-merge-base/raw-20261211T174336Z/issues/I-20261211T174336Z-A.md
- verdict: pass
## 决策
gate 入口规范化 two-dot → merge-base..head；three-dot 原样；merge-base 失败 fail-open；门禁强度不变。
## 理由
git diff A..B 比较两树，B 落后时上游编辑反向显示为本分支改动；merge-base 作左界只看本分支提交。单一入口规范化避免改所有调用方。
## 边界
不改 skip-gate 语义；不放宽治理检查；不跳过 pretests。
