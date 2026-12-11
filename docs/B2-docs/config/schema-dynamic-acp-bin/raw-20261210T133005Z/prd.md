# PRD — config schema 接受动态 FREELY_ACP_<TOOL>_BIN 键

## Goal
让 `freely doctor` 在配置了 overlay/自定义 ACP 工具（如 hwcloud）的项目上不再误报 `config_schema: INVALID`，同时保持未知键与类型错误的 fail-closed。

## 实现方案
1. `docs/system/workspace/scripts/quality/config_schema.py`：增加模式 `^FREELY_ACP_[A-Z0-9_]+_BIN$`，未知键检查命中时校验 str 类型后跳过 unknown-key 判定。
2. 新增 `test-config-schema-dynamic-acp-bin.py`：T1 动态键接受、T2 未知键拒绝、T3 内置键类型错误、T4 动态键类型错误。

## Dev-Loop Handoff
- 严格 TDD：基线 RED（4/6），修复后 GREEN（6/6）。
- 不触碰 schema.yaml 键声明、运行时键派生逻辑、doctor 接线。
- 完成后在 test 工位重跑，再走 pr-create → pr-review → pr-merge → wt-close。
