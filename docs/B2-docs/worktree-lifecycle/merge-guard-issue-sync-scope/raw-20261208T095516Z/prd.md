# PRD: pr-merge 受保护 ref 同步修复
## Goal
消除 pr-merge 同步 checked-out develop 时的假脏与合并死循环。
## 实现方案
按当前分支判定同步方式：checked-out target → `git merge --ff-only`；否则 update-ref。
## Dev-Loop Handoff
RED 静态断言→改脚本→GREEN→真实合并回归。
