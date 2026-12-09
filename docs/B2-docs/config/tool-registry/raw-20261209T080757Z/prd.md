# PRD — slot base_tool 解析统一

## Goal
以 registry 已注册工具/alias 的最长前缀解析 slot base_tool，消除硬编码分歧。

## 实现方案
共享 resolver → query CLI / runtime / harness_config 三处接入 → 单测。

## Dev-Loop Handoff
- owner: I-20261209T080757Z-A
- RED: 基线 resolver 不存在
- GREEN: 用例通过
