# PRD: wt-create develop 同步修复
## Goal
远端前进时 wt-create 不再污染 checked-out develop 主工作树。
## 实现方案
checked-out develop 先 dirty preflight 再 merge --ff-only；非 checkout 分支保留 update-ref。
## Dev-Loop Handoff
RED 契约→实现→GREEN→PR。
