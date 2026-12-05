---
schema_version: '1'
local_id: raw-20261201T063244Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  gitee:
    issue_id: IKZAKW
    url: https://gitee.com/zhaoquan/freely/issues/IKZAKW
    synced_at: ''
  github:
    issue_id: '4790'
    url: https://github.com/chatterzhao/freely/issues/4790
    synced_at: '2026-12-05T07:07:30Z'
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-01T06:32:46Z'
updated_at: '2026-12-05T07:07:31Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-05T00:00:00Z'
closeout_note: 诉求已被现 develop 实现覆盖：platform-adapter.py:224 _retry_read 包裹 _probe_handler(3
  次重试/失败不缓存, raw-20261103T132526Z/75fc317c5) + detect_reason 分支区分 timeout/auth + test_probe_retries_transient_failure(raw-20261102T130603Z/880777fad)；三条修复建议均已满足，无需再实现。
severity: P2
---

# fix: GitHub 冷探针 10s 超时误判平台不可用

workflow_kind: fix

## fix: GitHub 冷探针 10s 超时误判平台不可用

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T063244Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-01T06:32:46Z |
| updated | 2026-12-01T06:32:46Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T063244Z`。实现前请用 `wt-create --raw-key 20261201T063244Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象
raw-20261201T042749Z 双平台收口时，`bin/issue-sync close` 报 `platform unreadable: configured but handler unavailable`，GitHub/Gitee 同时判为不可用；随后同一命令重试 rc=0，两平台均 closed。平台实际可用（gh 已登录、API 正常）。

## 根因
`platform-adapter.py` 的 `_probe_handler` 对 `detect_reason()` 使用 10s 超时（`gh timed out after 10s`）。Windows 上冷进程首次 `gh` 调用（DNS/代理/TLS 冷启动）实测 10.4s 超时，第二次约 3.9s 成功。探针结果在进程内缓存，首次失败即把平台标记 unavailable，后续 `configured_platforms()` 仍含该平台 → `find_open_replicas_by_local_id` 报 degraded，close 全平台失败并拒绝推进。

## 影响
- 慢网/冷启动环境里，单次超时即可让收口/对账全盘失败；命令表面给出「配置了但 handler 不可用」，与真实原因（超时）不符，误导排查。
- 失败与重试结果不一致，门禁行为不确定。

## 修复建议
1. detect 探针超时与重试分开：冷启动首探给更长预算（如 30s）或区分 timeout 与真实不可用，timeout 按 `_retry_read` 重试至少一次再定性。
2. 报告文本区分 `timeout` 与 `command missing/auth failed`，便于用户判断重试是否有意义。
3. 补测试：第一次超时、第二次成功的场景必须判定 available（不允许单次 timeout 永久降级）。

## 临时处置
重试一次 `bin/issue-sync close` 即成功；已记录在 acceptance-5.log 的 Notes。
