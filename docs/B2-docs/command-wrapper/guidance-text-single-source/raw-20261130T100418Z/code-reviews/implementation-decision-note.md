# Implementation Decision Note — I-20261130T100418Z-A

- decision: 升级 6 个落后 example + 处理 1 个边界项（`.env.example`），新增一个 parity 测试脚本并接线到 `bin/test-all`，复用 `command-wrapper/guidance-text-single-source` story。
- why_this: 7 个文件共享同一根因——example 作为运行时真源的用户可见投影，缺少自动一致性判据，导致运行时演进时被遗漏。单一 parity 测试同时修复「当前落后」与「未来漂移」，符合用户「同步进化」诉求。
- alternatives: 只改文件不加测试（无防线）；从真源自动生成（AGENTS.md/ai-auth schema 不可统一生成，过度工程）；拆 7 个 issue（共享根因且违背用户明确要求）。
- boundary: 不读取真实凭据（`~/.ai-auth/` 等），不改运行时 consumer 行为；`agent-table.toml.example` 已达标不动；平台只由 `freely feedback` 创建 raw issue，本 lane 不做平台写。
- residual_risk: ai-auth 示例的具体模型名会随厂商快速演进；本实现用「结构正确 + 占位符模型名」而非硬编码某厂商模型，降低后续漂移，但仍需 parity 测试在字段结构变化时更新。
