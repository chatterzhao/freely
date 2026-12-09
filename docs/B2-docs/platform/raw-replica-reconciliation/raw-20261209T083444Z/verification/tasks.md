# Tasks: I-20261209T083444Z-A

- [x] T1 新增 `docs/system/workspace/scripts/lifecycle/replica_registry.py`：`replica_title_marker` / `match_raw_replica_title` / `unregistered_replica_diagnostics`（owner: I-20261209T083444Z-A）
- [x] T2 `raw-reconciliation-gate.py` 导入并调用 `unregistered_replica_diagnostics`，命中时追加诊断并 fail-closed（owner: I-20261209T083444Z-A）
- [x] T3 `bin/issue-sync.d/lib-platform.sh:_gitee_find_by_local_id` 改为 `--state all` 分页发现，更新注释（owner: I-20261209T083444Z-A）
- [x] T4 写单测 `docs/system/workspace/scripts/tests/test-replica-discovery-unregistered.py`（AT-001..005），RED→GREEN（owner: I-20261209T083444Z-A）
- [x] T5 真实 Gitee list `--state all` 冒烟 + gate 对 raw-20261209T023737Z 产出 unregistered 诊断（owner: I-20261209T083444Z-A）
