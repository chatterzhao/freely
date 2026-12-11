---
candidate_id: C-20261211T080419Z-A
status: promoted
source_raw: raw-20261211T080419Z
created_at: 2026-12-11
milestone: M-20261211T080419Z-A
---

## C-20261211T080419Z-A: feedback 把角色 skipped 视为成功

- status: promoted
- milestone: M-20261211T080419Z-A
- promoted_issue_id: I-20261211T080419Z-A
- promoted_issue_path: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/issues/I-20261211T080419Z-A.md
- title: cmd_feedback 汇总循环识别 status=skipped 为成功，仅 error 失败
- anchor_refs: `platform-adapter.py:1495-1499`（skipped 是显式设计）；`runtime/freely:25705`（_err_count 累加）
- decision_reason: 角色模式下 intake 跳过是预期行为，调用方误判导致每次 feedback 假失败，破坏自治反馈循环。
- next_action: B2 物化 I-20261211T080419Z-A；RED→dev→GREEN。
- revisit_trigger: 若 adapter 新增其他非错误状态，复用同一分类逻辑。
- acceptance_criteria:
  - 配置 primary/intake 时 feedback rc=0，skipped 不计失败。
  - status=error 仍计失败并 rc=3。
  - legacy（无角色）行为不变。
