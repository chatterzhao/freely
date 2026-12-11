---
issue_id: I-20261211T072539Z-A
issue_path: docs/B2-docs/agent-orchestration/reviewer-identity/raw-20261211T072539Z/issues/I-20261211T072539Z-A.md
phase_state: completed
---

- issue_id: I-20261211T072539Z-A
- issue_path: docs/B2-docs/agent-orchestration/reviewer-identity/raw-20261211T072539Z/issues/I-20261211T072539Z-A.md

# Implementation Decision Note: I-20261211T072539Z-A

## 决策
FREELY_HOME 失效（路径不存在或不含 agent-table.toml）时，身份解析 fallback 到 PROJECT_ROOT。

## 为何不复制 agent-table.toml
`runtime/bootstrap_contract.py:43` 明确禁止 copy，保持 single-source-of-truth。复制会产生多份真相，故否决。

## 为何改两处
- `owner_lane.py::_home()` 是 daemon / owner lane 的权威解析入口。
- `pr-review-guarded` 自带一份 fallback 逻辑（line 380-392），未走 owner_lane，需同步修。

## 范围纪律
只改身份解析 fallback；不改 init 写入语义、不改 wt-adopt-pr ROOT_DIR。
