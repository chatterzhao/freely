# Implementation Decision Note — I-20261211T141643Z-A
- issue_id: I-20261211T141643Z-A
- issue_path: docs/B2-docs/review/fork-exit/raw-20261211T141643Z/issues/I-20261211T141643Z-A.md
- verdict: pass
## 决策
dropped 为非阻塞分岔（不授权合并）；放弃收口命令化，先归档后删分支，fail-closed。
## 理由
141830Z 已补 adapter close-pr，放弃路径可直接复用；refs/archive 保证未合并 tip 可恢复，消除 force discard 风险；727 真实 review 文档全解析证明加 dropped 不破坏历史契约。
## 边界
B1 dropped 判断仍是人的判断；不改 review-verdict.sh pass-only；不读令牌。
