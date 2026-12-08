---
b1_id: B1-20261208T134959Z
phase_state: completed
source_raw: raw-20261208T134959Z
produced_candidate: C-20261208T134959Z-A
created_at: 2026-12-08
---
# B1_IBM: issue 认领租约（TTL + 过期接管）

## 0. 设计意图审计
关键词广搜：doing-claims / wt-claim-decision / claim_doing / heartbeat / lease / take-over / device_id / session_id / harness / release-doing。
现有链（platform-adapter.py:1318-1530）：平台 doing label + 本地 `.freely/doing-claims/<key>.json`（session/agent/device/worktree/claimed_at/updated_at），wt-create:414 通过 `wt-claim-decision` 一次决策（holders→3、local_owned→3、resume→0、free→claim）。
缺口：无 TTL/心跳/过期判定；共享 session_id 的多会话无法区分；崩溃后 claim 永久锁死，只能人工 release-doing。
锚点：raw-20261205T084654Z（doing claim 原子认领）、raw-20261207T103836Z（只读查询不写认领）、raw-20261208T105122Z（读失败不伪造 absence）。
外部锚点 URL（原文引用）：https://github.com/chatterzhao/freely/issues/4835（本 issue 副本）、https://gitee.com/zhaoquan/freely/issues/IL0HAE；重复做工实证见 https://github.com/chatterzhao/freely/issues/5044 的并发合并日志。
四问：Q1 不锁死、可接管；Q2 复用现有 claim 文件与决策链，不新建第二套注册表；Q3 无反设计；Q4 未过期仍拒绝（不放宽），过期可接管且留痕。
## Decision: 本 lane 实现最小可行租约：claim 记录新增 harness/heartbeat_at/lease_expires_at（TTL 默认 60 分钟，env 可配）；`claim_is_expired()` 判定；`wt_claim_decision` 对未过期外会话仍拒绝、过期则审计 takeover 后放行、同会话 live 平台 claim 视为 resume。git ref CAS / 平台 comment 可见性列为后续（有 open questions，不在本 lane 拍板）。
## Candidate
- candidate_id: C-20261208T134959Z-A
- status: promoted
- milestone: M-20261208T134959Z-A
