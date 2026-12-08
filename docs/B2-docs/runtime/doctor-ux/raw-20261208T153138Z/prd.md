# PRD: doctor UX
## Goal
init/doctor --help 可用，诊断失败给出可执行下一步。
## 实现方案
cmd_init/cmd_doctor 增加 --help 分支；agent identity 失败追加配置指引。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
