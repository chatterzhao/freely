# PRD: tree-equivalence fallback

- issue_id: I-20261211T071653Z-A

## 目标
让 wt-close 在 branch tree == target tree 时接受零损失丢弃，输出 tree hash 证据。

## 非目标
不放宽真实 tree 差异的阻断；不改 reason 门禁。

## 验收
2/2 测试 OK；tree_equivalent 字段可见。
