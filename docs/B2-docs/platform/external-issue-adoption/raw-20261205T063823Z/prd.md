# PRD: 外部 issue 收养
## Goal
把平台上无 raw-key 的用户手建 issue 收养进 B1 生命周期。
## 实现方案
issue-adopt.py 铸造 raw-key、规范标题（走 adapter）、物化本地 B1 文档、平台 comment 留证；freely issue-adopt CLI。
## Dev-Loop Handoff
RED 契约→实现→GREEN→PR。
