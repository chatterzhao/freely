---
issue_id: I-20261210T120211Z-A
issue_path: docs/B2-docs/runtime/config/raw-20261210T120211Z/issues/I-20261210T120211Z-A.md
---

- issue_id: I-20261210T120211Z-A
- issue_path: docs/B2-docs/runtime/config/raw-20261210T120211Z/issues/I-20261210T120211Z-A.md

## Implementation Decision Note

- decision: 新增独立 helper `project_root_repair.py` 判定并修复失效的 PROJECT_ROOT，写入统一走 `freely_config.py upsert`，并向 `.freely/run/project-root-repair-audit.jsonl` 追加审计；`load_config()` 在存在性硬失败前调用 helper，修复后重新 source config，失败路径给出正确路径提示。
- why_this: 迁移/复制/恢复项目后 config 里的绝对路径失效是 dogfood 实际阻塞；运行时已通过 `--project` 拿到正确目录，复用这个真源自愈，一次修复后所有读配置命令恢复可用，且可审计可回滚。
- alternatives_considered: 仅改进错误文案（拒绝：用户仍需手工改配置，未解决阻塞）；把 PROJECT_ROOT 改相对路径（拒绝：超出 bug 范围，影响全部 consumer）；在 shell 内直接 sed 改 TOML（拒绝：绕过转义/类型处理且不可测）。
- boundary_non_goals: 不处理 scan 把 prunable worktree 列为 ready 的问题（另开 raw）；不改 FREELY_HOME；不改 config schema；不引入新配置键。
- residual_risk: 低。helper 只在配置值目录不存在、且候选目录含 `.freely/config.toml` 且与配置值 realpath 不同时写入；健康配置严格 no-op；upsert 失败或候选无效时不写任何文件，load_config 保留原硬失败路径。端到端已用迁移后的真实项目验证 doctor/live-status 可用。
