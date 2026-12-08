---
issue_id: I-20261204T115635Z-A
issue_path: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/issues/I-20261204T115635Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261204T115635Z-A
- issue_path: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/issues/I-20261204T115635Z-A.md
## Implementation Decision Note
- decision: argv 传路径 + bash 展开 trim + 不吞错 + TOTAL_FAILED 非零退出。
- why_this: 消除 MSYS 路径与大环境 xargs 双重问题；错误可见；失败不再静默成功。
- alternatives_considered: cygpath -w（仅 Windows，跨平台不稳，否决）；吞错（误导诊断，否决）。
- boundary_non_goals: 不改 skill 内容/frontmatter；不放宽测试断言。
- residual_risk: name trim 的 bash 展开在极端空白字符下需实测，已由 dry-run 覆盖。
