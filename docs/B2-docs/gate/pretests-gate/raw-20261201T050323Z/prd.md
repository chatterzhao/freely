# PRD: pretests-gate tasks 路径 POSIX 化
## Goal
Windows staged 模式下 tasks.md 不再因反斜杠路径被误判缺失。
## 实现方案
derive_tasks_path 返回 Path(...).as_posix()；显式 tasks_path 保持不变。
## Dev-Loop Handoff
RED（WindowsPath stub）→实现→GREEN→PR。
