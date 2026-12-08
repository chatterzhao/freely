---
issue_id: I-20261208T083630Z-A
issue_path: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/issues/I-20261208T083630Z-A.md
phase_state: done_b2_ibm
---
- issue_id: I-20261208T083630Z-A
- issue_path: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/issues/I-20261208T083630Z-A.md
## Implementation Decision Note
- decision: 进入时断言 develop clean；issue-sync add/commit 失败即 reset 回滚；错误引导改封装命令。
- why_this: 孤儿 staged 阻塞所有合并；非原子 commit 留残状态；裸 git 违反 AGENTS 速查表。
- alternatives_considered: 只加事后守卫（晚于写入，无效，否决）；吞失败（制造孤儿 staged，否决）。
- boundary_non_goals: 不重叠 raw-20261208T080623Z / raw-20261204T134806Z / raw-20261128T135604Z。
- residual_risk: 合法的工具生成文件（projection.lock）若在 merge 前存在会被守卫拦；需调用方先提交或清理。
