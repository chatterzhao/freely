# PRD: doctor install_state 源码模式
## Goal
源码 checkout 的 doctor 不误报 install_state 错误。
## 实现方案
git checkout 时输出 not_applicable 与指引；安装版仍严格校验。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
