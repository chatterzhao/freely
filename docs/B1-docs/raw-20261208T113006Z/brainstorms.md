---
b1_id: B1-20261208T113006Z
phase_state: completed
source_raw: raw-20261208T113006Z
produced_candidate: C-20261208T113006Z-A
created_at: 2026-12-08
---
# B1_IBM: closeout gate 与 pr-create 门禁互锁死锁

## 0. 设计意图审计
广搜关键词：durability / _reached_develop / _open_pr_to_develop / platform_state / _no_open_replicas / cmd_close / reconciliation projection / content_diverged。

死锁两侧（多文档交叉）：
- `raw_closeout_gate.py:192` durability 判据强制 `_reached_develop or _open_pr_to_develop`，本地 committed 但无 PR 即拒。
- `pr-create-guarded:112` 要求 raw 副本一致（平台已关）；`raw-reconciliation-gate.py:61-64` 已修 absorbed→closed 投影（110554Z）。
- 实际后果：关平台需要 PR，提 PR 需要关平台，任何新 fix lane 都死锁；只能靠底层 `close-orphans` + 手工 commit 绕过。

既有模式锚点：
- `find_open_replicas_by_local_id` 用 `ok: False` 表达读取失败，绝不伪造 absence（raw-20261125T071429Z）。
- `_no_open_replicas` 原仅支持 I-*，对 raw 直接返回 0（false absence，必须扩展）。
- 外部锚点 URL（原文引用）：https://github.com/chatterzhao/freely/issues/5044（本 issue 副本）、https://gitee.com/zhaoquan/freely/issues/IL1EJP；死锁实证 https://github.com/chatterzhao/freely/issues/5036（原登记 110554Z）。

四问：Q1 关单合法性——平台副本已关且本地终态 committed 即为合法终态；Q2 职责分层——gate 只读本地声明，batch 做真实平台核实；Q3 无反设计——沿用 `_no_open_replicas` 单一真源；Q4 不放宽门禁——open/unknown 仍拒。

## Decision: ① gate durability 接受「本地 committed + platform_state=closed + platform_ids 非空」第三判据；② batch 对已关副本的 absorbed raw 跳过 close（真实核实）；③ 扩展 `_no_open_replicas` 支持 raw-*（传 kind=raw）。

## Candidate
- candidate_id: C-20261208T113006Z-A
- status: promoted
- milestone: M-20261208T113006Z-A
