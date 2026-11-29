# PRD: strict raw close 的阶段感知原因与可重试认证

- issue_id: I-20261129T083916Z-A
- raw: raw-20261129T083916Z

## Goal

让 `phase_state=dropped` 的 raw 副本被关闭时，在 GitHub 留下 **`not planned`** 而不是 `completed`，并把三条已判定 dropped 的历史 raw 真正同步到双平台；全过程只走封装命令，保持「全平台门禁认证 + partial 可重试」，不新增平台写通道、不伪造生命周期。

## 现状与缺口

| # | 位置 | 现状 | 后果 |
|---|---|---|---|
| 1 | `docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py:102-108` | 调 `close-local-id` 时无 reason 实参 | 相位信息在 effect 层丢失 |
| 2 | `docs/system/workspace/scripts/sync/platform-adapter.py:1978-1983` | CLI 把 `close_reason` 硬编码为 `"completed"` | dropped 在平台被标成 completed |
| 3 | `bin/issue-sync.d/cmd-close.sh:157` | `close-local-id "$local_id" "$platform_ids" "completed" "$kind"` | `"completed"` 占 kind 位，kind 落到被忽略的 `a[5]`，标题族过滤失真 |
| 4 | `docs/B1-docs/raw-20260725T072209Z` / `raw-20260807T120649Z` / `raw-20261103T063348Z` | `phase_state=dropped` + `platform_state=open`（平台副本实际已于 2026-11-26 CLOSED，缓存未认证） | 每次 scan 重新排队（`task-lifecycle-scan.py:988`） |

执行原语侧已具备能力：`close_local_id(close_reason=...)`（`:1325-1326`）→ `_close_from_truth`（`:1376` `handler.close_issue(issue_id, close_reason, "")`）。缺口只在「谁选原因」与「CLI 是否透传」。

## 实现方案

### 1. `raw_lifecycle_effects.close_platforms()`：相位 → 原因

```python
_PLATFORM_CLOSE_REASONS = {"absorbed": "completed", "dropped": "not planned"}

def _close_reason_for(metadata: dict) -> str:
    phase = str(metadata.get("phase_state") or "").strip()
    reason = _PLATFORM_CLOSE_REASONS.get(phase)
    if not reason:
        raise ValueError(f"no platform close reason for phase_state={phase!r}")
    return reason
```

调用点改为（Phase 1 校验之后、平台写之前计算）：

```python
reason = _close_reason_for(metadata)
...
[sys.executable, str(adapter), "close-local-id", local_id,
 json.dumps(platform_ids), "raw", reason]
```

`contract_transition(metadata, "platform_closed")` 仍是第一道闸：非终态在触达平台前失败；映射缺失（理论上已被契约挡掉）同样在平台写之前抛错，避免「平台先留痕、本地后失败」。

### 2. `platform-adapter.py`：reason 透传 + 白名单

```python
_CLOSE_REASONS = {"completed", "not planned"}

def _close_reason_arg(value: str) -> str:
    reason = (value or "").strip() or "completed"
    if reason not in _CLOSE_REASONS:
        raise SystemExit(f"[ERROR] unsupported close reason: {reason!r}")
    return reason
```

CLI 分支：

```
close-local-id  <local_id> <platform_ids-json> [kind] [reason]
close-local-ids <ids-json> [kind] [reason]
```

`kind` 默认仍为 `linked`，`reason` 默认 `completed`（老调用方零感知）。

### 3. `cmd-close.sh:157`：纠正 kind 位漂移

```bash
result=$(python3 "$adapter" close-local-id "$local_id" "$platform_ids" "$kind" "completed" 2>&1) || rc=$?
```

`close-orphans` 仍固定 `completed`——它不承担 dropped 语义（非目标）。

### 4. `raw_lifecycle_effects.py:219`（linked 路径）

显式传 `"linked"`，与上表契约对齐；行为不变。

### 5. 认证语义不动

`all_closed`（`closed` / `absent` 才算健康）+ `code == 0` 才写 `platform_state=closed`；rc 3 保持本地不动，可重试。本 lane 不修改 `_close_local_id_exit_code` 与 `_close_from_truth` 的判定。

## 测试设计（详见 verification/pre-tests.md）

- AT-001：adapter 层 stub（`configured_platforms` / `find_open_replicas_by_local_id` / `_handler_for`）→ partial 3、retry 0、reason 透传、不可读≠absent。
- AT-002：effect 层 stub（`subprocess.run`）→ rc3 不写文件、rc0 写 closed 且 dropped 证据逐字保留、argv 正确。
- AT-003：结构断言 → CLI 与 `cmd-close.sh:157` 实参顺序、未知 reason 被拒。
- AT-004：真实平台 → 三条 raw 双平台关闭、GitHub `not planned`、fresh scan 清零。

## Dev-Loop Handoff

- 顺序：先写测试（AT-001/002/003）→ RED 确认 → 改 effect + adapter CLI + cmd-close.sh → GREEN → AT-004 真实关闭 → pr-create-guarded。
- **RED 阶段事实纠正（B1 §0.4）**：三条 raw 的六份副本已于 2026-11-26 CLOSED，本地 `platform_state=open` 是未认证缓存。因此 AT-004 的语义是「用封装 close 认证本地状态」，不是「重新关闭平台副本」；平台原因不可回改，原因修复的正确验收面是 AT-001/002/003（open 副本关闭时的 argv 与 handler 断言）。
- 三条 raw 的真实关闭必须在 GREEN 之后执行，且逐条留回执；不得用 `--force`/`--allow-degraded` 绕过。
- 若 AT-004 出现 partial（rc 3），按幂等重试一次并留证据，不得手工逐平台调用。
- 交付物：`docs/system/workspace/scripts/tests/test-close-reason-phase-aware.py`、改动四处调用点/实现、三条 raw 的关闭回执与 fresh scan 输出。
