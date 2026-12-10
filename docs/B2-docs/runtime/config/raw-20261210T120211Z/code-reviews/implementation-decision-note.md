# Implementation Decision Note: I-20261210T120211Z-A

- issue_id: I-20261210T120211Z-A
- issue_path: docs/B2-docs/runtime/config/raw-20261210T120211Z/issues/I-20261210T120211Z-A.md
- decision: 独立 helper `project_root_repair.py` + `load_config()` 钩子，写入统一走 `freely_config.py upsert`

## 为什么这样实现

1. **单一职责**：修复判定、upsert、审计都在一个 ≤120 行的 Python helper 中，可独立单测；`load_config` 只增加 12 行钩子，不继续膨胀历史单体脚本。
2. **不重造 TOML 序列化**：复用 `freely_config.py upsert`，转义/类型与既有配置写入一致。
3. **失败安全**：helper 不抛异常到 shell；无法确认候选是 freely 项目时输出 `failed:*` 且不写任何文件，`load_config` 保留原硬失败路径。
4. **可审计**：每次修复追加 `.freely/run/project-root-repair-audit.jsonl`，含 from/to/reason/timestamp/config，可追溯与回滚。
5. **健康配置零扰动**：配置值目录存在时直接 `noop`，不写文件、不输出噪声。

## 取舍

- 未修复 scan 把 prunable worktree 列为 ready 的问题：独立边界，另开 raw 处理，避免 scope 混合。
- 未改 FREELY_HOME：本 issue 验收只针对 PROJECT_ROOT 硬失败，保持最小改动。

## 验证

- RED：helper 缺失 → 单测 exit 1；develop 基线 doctor 报 `PROJECT_ROOT directory does not exist` exit 1。
- GREEN：三分支单测全绿；迁移项目 doctor/live-status 均可用，config 被修正，审计记录存在。
- 证据见 `verification/test-evidence/`。
