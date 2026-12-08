# PRD: self-host hook 同步
## Goal
自举 init 不删除 .githooks，拷贝失败不破坏现状。
## 实现方案
source==target 短路；临时目录 cp + mv 原子替换。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
