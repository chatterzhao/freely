# PRD: init --auto 先 materialize 模板再校验
- issue_id: I-20261211T173716Z-A
## Goal
greenfield 项目用 `freely init --auto` 可完成 bootstrap：先落地 `templates/*.md.template`，再做 --intent/--constitution 存在性校验。
## 实现方案
在 `cmd_init` 内把既有模板复制循环前移到存在性校验之前；保持行数中性或净减。
## Dev-Loop Handoff
RED：greenfield `--auto` 当前失败（intent file not found）。GREEN：测试脚本在临时目录跑 init --auto，断言退出 0 且两份文档落地；`bin/check-runtime-size` 仍绿。
