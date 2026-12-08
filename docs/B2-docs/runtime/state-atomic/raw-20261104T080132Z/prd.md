# PRD: workcell 状态原子写
## Goal
消除半写文件与静默默认值。
## 模块
1. write_workcell_state 原子写 + 版本字段。2. 读侧 corrupt 判定。3. 回归测试。
## Handoff
pre-tests 三条 AT；IDN 五字段。
