# Implementation Decision Note — I-20261211T163835Z-A
- issue_id: I-20261211T163835Z-A
- issue_path: docs/B2-docs/tooling/doing-local-state/raw-20261211T163835Z/issues/I-20261211T163835Z-A.md
- verdict: pass
## 决策
独立 state 文件 + 官方 CLI + scan 只读合并；marked_at 供 1h 判断；不改平台语义。
## 理由
scan 快照每次覆盖，doing 标签必须独立于它；只读合并保证 scan 不改任务集合/标签。
## 边界
不改平台 CAS（见 163827Z）；不放宽门禁。
