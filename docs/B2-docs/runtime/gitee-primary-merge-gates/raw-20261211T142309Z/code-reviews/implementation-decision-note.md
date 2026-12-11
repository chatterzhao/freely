---
issue_id: I-20261211T142309Z-A
issue_path: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/issues/I-20261211T142309Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261211T142309Z-A
- issue_path: docs/B2-docs/runtime/gitee-primary-merge-gates/raw-20261211T142309Z/issues/I-20261211T142309Z-A.md

# Implementation Decision Note — I-20261211T142309Z-A

- 决策：复用既有 platform-roles primary 与 platform-adapter pr_open_check，不新增抽象。
- 备选：在两处 gate 内自行枚举平台 API（否决：重复真源、易漂移）。
- 风险：pr_open_check 读失败返回 error 时保持 None（debt），不伪造 absence，与既有 fail-closed 语义一致。
