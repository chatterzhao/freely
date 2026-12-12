# Implementation Decision Note — I-20261211T163827Z-A
- issue_id: I-20261211T163827Z-A
- issue_path: docs/B2-docs/tooling/doing-toctou/raw-20261211T163827Z/issues/I-20261211T163827Z-A.md
- verdict: pass
## 决策
复用 163835Z 的稳定本地 doing 缓存缓解 TOCTOU；平台 CAS 不支持，记 clone-conflict-retry guidance，不改平台写语义。
## 理由
check+claim 非原子无法在 agent 侧消除；本地先打标 + marked_at 让抢占窗口可控，且 1h steal 判断有稳定依据。
## 边界
不放宽门禁；不实现平台 CAS（无 API 支持）。
