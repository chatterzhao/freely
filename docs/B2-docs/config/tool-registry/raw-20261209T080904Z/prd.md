# PRD — fork 能力改由 registry 声明驱动

## Goal
fork 能力由 registry 声明单一驱动，消除两处硬编码 dict，保证自定义工具可纯配置接入且两校验器结论一致。

## 实现方案
1. `harness_config.py` 新增 `fork_mode_for()` 共享 helper，`_capabilities()` 改用之。
2. `harness_status.py` 删除 `FORK_MODE`，导入同一 helper。
3. `tool-registry.toml` 4 个 `[*.session]` 增加 `fork_mode`（claude/opencode=native，codex/cline=degraded）。
4. 单测验证自定义工具与内建工具。

## Dev-Loop Handoff
- owner issue: I-20261209T080904Z-A
- RED: 基线单测失败（自定义工具 fork=unsupported/degraded）
- GREEN: 两校验器结论一致，内建工具不回归
