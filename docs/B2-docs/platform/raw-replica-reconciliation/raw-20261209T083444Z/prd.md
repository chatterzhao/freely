# PRD: replica 副本跨状态发现 + 未登记副本诊断

## Goal

让 `freely issue-sync update` 能找到并刷新「已关闭 / 陈旧」的平台副本（不再因只在 open 状态搜索而 `skipped`），从根上打破 replica reconciliation 的永久 `content_diverged` 死锁；同时让门禁对「平台侧存在副本但本地 `platform_ids` 未登记」显式报 `unregistered_replica`，而不是沉默跳过。

## 实现方案

1. **写侧跨状态发现**（`bin/issue-sync.d/lib-platform.sh`）
   - `_gitee_find_by_local_id(local_id)` 现状：`gitee-issue.py list --state open --per-page 50`，只在首 50 条 open 中匹配 `[RAW-<key>]`。
   - 改为：分页遍历 `--state all`（每页 100、最多 N 页），标题包含 `[RAW-<key>]`（`raw-*`）或 `[<id>]`（其它）即返回该 number；命中后仍由调用方 `_update_platform_ids` 登记。
   - 保持返回契约（stdout 单个 number，失败返回非 0）。
2. **读侧未登记诊断**（`docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py`）
   - `main()` 中已有 `replicas = discover_raw_replicas(...)` 与本地 `platform_ids`。新增：对每个配置平台，若 `replicas[platform].status == ok` 但本地 `metadata.platform_ids` 不含该平台 → 追加 `{"scope": platform, "code": "unregistered_replica", "detail": ..., "suggested_command": "freely issue-sync update <key>"}`，并置 `ok=False/decision=block`。
3. **测试**（`docs/system/workspace/scripts/tests/test-replica-discovery-unregistered.py`）
   - 纯函数：`match_raw_replica_title(title, local_id)` → bool（供 lib 逻辑对照）。
   - 纯函数：`unregistered_replica_diagnostics(configured, replicas, platform_ids)` → list[dict]。

## Dev-Loop Handoff

- 实现文件：`bin/issue-sync.d/lib-platform.sh`、`docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py`。
- 为可单测，把「标题匹配谓词」与「未登记诊断计算」抽为 Python 纯函数，放在 `docs/system/workspace/scripts/lifecycle/replica_registry.py`，shell 端保持等价实现并用测试锁定两端一致。
- RED：`replica_registry` 不存在 → ImportError。
- GREEN：实现后两测试通过；并跑 `gitee-issue.py list --state all` 冒烟确认 API 接受 all。
- 运行 lane：`feature-local`。
