---
issue_id: I-20261211T080419Z-A
issue_path: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/issues/I-20261211T080419Z-A.md
phase_state: completed
---

- issue_id: I-20261211T080419Z-A
- issue_path: docs/B2-docs/platform/platform-roles/raw-20261211T080419Z/issues/I-20261211T080419Z-A.md

## Implementation Decision Note

- decision: cmd_feedback 汇总循环增加 `elif [[ "$_st" == "skipped" ]]` 分支，记录角色跳过、不计 _err_count；error 仍失败。
- why_this: skipped 是 adapter 在角色模式下的显式成功语义（LAWS 4f no silent omission），调用方误判为失败会让每次 feedback 假失败，破坏自治反馈循环。
- alternatives_considered: (A) adapter 对 intake 返回 created——破坏 primary 权威，否决；(B) 本方案，采纳；(C) 关闭角色模式——开倒车，否决。
- boundary_non_goals: 不改 adapter、不改角色解析、不改门禁。

