---
issue_id: I-20261130T100418Z-A
issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/issues/I-20261130T100418Z-A.md
phase_state: done_b2_ibm
---

## Implementation Decision Note

- issue_id: I-20261130T100418Z-A
- issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/issues/I-20261130T100418Z-A.md

- decision: 升级 6 个落后 example（`config.toml.example` 补 6 键、`AGENTS.md.example` 对齐运行时章节与命令、`ai-auth` 三份槽位配置按 ai-cli 生成结构重写、`zshrc-aliases.example` 加槽位绑定）+ 处理边界项 `.env.example`，新增 `test-example-runtime-parity.py` 六个检查并接线 `bin/test-all` 的 CORE 与 ci 数组。复用 `command-wrapper/guidance-text-single-source` story。

- why_this: 7 个文件共享同一根因——example 作为运行时真源的用户可见投影，缺少自动一致性判据，运行时演进时被遗漏。单一 parity 测试同时修复「当前落后」与「未来漂移」，对齐用户「同步进化」诉求。E2E 断言直接用 `config_schema.py` rc 0 + 全 schema 键声明，因为 `freely doctor` 对 config 错误是 diagnostic-only/fail-open（`runtime/freely:24775-24778`），不能充当机器判据。

- alternatives_considered: 只改文件不加测试（无防线，继续漂移，否决）；从真源自动生成 example（`AGENTS.md` 与 ai-auth 工具特定 schema 无法统一生成，过度工程，否决）；拆 7 个独立 issue（共享根因且违背用户明确要求，否决）；新建 `docs/example-templates` epic（与既有 `guidance-text-single-source` story 能力域重叠，否决）。

- boundary_non_goals: 不读取真实凭据（`~/.ai-auth/` 等完全不读），不改运行时 consumer 行为，`templates/agent-table.toml.example` 已达标不动，不新增平台写通道（平台写只走 feedback / issue-sync / pr-* 封装命令），不修改 `contracts/config/schema.yaml`。

- residual_risk: ① ai-auth 示例的具体模型名会随厂商快速演进——用「结构正确 + 占位符模型名」而非硬编码厂商模型降低漂移，但字段结构变化时 parity 测试需更新；② 4 条 `bin/*` projection drift 与 1 条 `t-projection-01.sh` 失败在 develop 基线已存在，本 lane 实测同样的失败，未引入新回归；③ 本轮 `freely doctor` 的 config 诊断仍为报告型（fail-open），这是运行时既有设计，本 lane 不改其退出码语义。
