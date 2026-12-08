# PRD: db daemon 会话脱离
## Goal
调用方退出不杀掉 freely-db daemon。
## 实现方案
两处 daemon 启动改 setsid，无 setsid 平台保留回退。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
