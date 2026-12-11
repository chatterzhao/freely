# Implementation Decision Note — I-20261211T141947Z-A

- issue_id: I-20261211T141947Z-A
- issue_path: docs/B2-docs/platform/gitee-search-fallback/raw-20261211T141947Z/issues/I-20261211T141947Z-A.md

## 决策
403 回退用单次 state-less `list --state ''` 读全量 + identity title 精准匹配 + 找到即停；不用 open/closed 双读，不用 body 关键词。

## 理由
- 用户指出 open/closed 分开调用是错误方式；Gitee v5 state-less 单次读覆盖全部（实测 78 条 / 4s）。
- raw-20261207T212131Z/061941Z 禁止退回全枚举 → 找到 identity 匹配即停。
- #4743 body 引用不算 replica → 只用 identity title 匹配。

## 边界
- 不放宽 fail-closed；不改 GitHub handler；不读令牌。
