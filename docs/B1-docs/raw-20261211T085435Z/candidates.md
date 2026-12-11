# Candidates

## C-20261211T085435Z-A: dogfood ACP 工位链路聚合项 —— dropped

- candidate_format_version: v2
- title: dogfood 初始化后 ACP 工位链路 4 断点（聚合）
- status: dropped
- decision_reason: 4 个断点均由专属 issue / 已合并实现覆盖，无独立 owner 价值；继续会形成第二套并行语义与重复工位
- design_verdict: dropped
- anchor_refs:
  - docs/B1-docs/raw-20261210T082831Z/issue.md
  - docs/B1-docs/raw-20261210T082550Z/issue.md
  - docs/B1-docs/raw-20261208T160811Z/issue.md
  - docs/B1-docs/raw-20261211T080723Z/issue.md（平台 pending / 未本地物化）
  - docs/B1-docs/raw-20261210T123321Z/issue.md
  - docs/B1-docs/raw-20261210T120250Z/issue.md
  - docs/B1-docs/raw-20261210T133005Z/issue.md
  - docs/B1-docs/raw-20261211T142429Z/issue.md
- next_action: dropped 收口 —— 提交 B1 终态 → pr-create → pr-review → pr-merge → comment 双平台 → issue-sync close → wt-close
- revisit_trigger: 若覆盖者 issue（尤其 raw-20261211T080723Z）被证实未覆盖某断点，再以新 raw 重新立项
- acceptance_criteria: []
- promotion_gate: N/A（dropped）
- open_questions: []
- accepted_reviews: []
