---
issue_id: I-20261208T152209Z-A
issue_path: docs/B2-docs/runtime/python-deps/raw-20261208T152209Z/issues/I-20261208T152209Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T152209Z-A
- issue_path: docs/B2-docs/runtime/python-deps/raw-20261208T152209Z/issues/I-20261208T152209Z-A.md
## Implementation Decision Note
- decision: requirements.txt 声明依赖，checker 报告缺失。
- why_this: 隐含依赖未声明导致干净机器 init 失败且只当 WARN。
- alternatives_considered: 自动 pip install（副作用大）；只改文档（不可执行）。
- boundary_non_goals: 不改 A2A server；不自动安装。
- residual_risk: init/doctor 尚未接入 checker（留后续迭代）。
